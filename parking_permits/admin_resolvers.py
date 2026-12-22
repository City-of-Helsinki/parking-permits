import logging
import re
from copy import deepcopy

from ariadne import (
    MutationType,
    ObjectType,
    QueryType,
    ScalarType,
    UnionType,
)
from dateutil.parser import isoparse
from django.conf import settings
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone as tz
from django.utils.translation import gettext_lazy as _

import audit_logger as audit
from audit_logger import AuditMsg
from parking_permits.models import (
    Address,
    Announcement,
    Customer,
    Order,
    ParkingPermit,
    ParkingPermitExtensionRequest,
    ParkingZone,
    Product,
    Refund,
    TemporaryVehicle,
    Vehicle,
)
from parking_permits.models.customer import generate_ssn
from parking_permits.models.vehicle import is_low_emission_vehicle
from parking_permits.services.parkkihubi import sync_with_parkkihubi
from users.models import ParkingPermitGroups

from .constants import EventFields, Origin
from .customer_permit import CustomerPermit
from .decorators import (
    is_authenticated,
    is_customer_service,
    is_inspectors,
    is_preparators,
    is_sanctions,
    is_sanctions_and_refunds,
    is_super_admin,
)
from .exceptions import (
    AddressError,
    CreatePermitError,
    EndPermitError,
    InvalidEmailError,
    ObjectNotFoundError,
    ParkingPermitValidationError,
    ParkingZoneError,
    PermitCanNotBeExtendedError,
    PermitLimitExceededError,
    SearchError,
    TraficomFetchVehicleError,
    UpdatePermitError,
)
from .forms import (
    AddressSearchForm,
    AnnouncementSearchForm,
    CustomerSearchForm,
    OrderSearchForm,
    PermitSearchForm,
    ProductSearchForm,
    RefundSearchForm,
)
from .models.order import OrderPaymentType, OrderStatus, OrderType
from .models.parking_permit import (
    ContractType,
    ParkingPermitEndType,
    ParkingPermitEvent,
    ParkingPermitEventFactory,
    ParkingPermitStatus,
)
from .models.refund import RefundStatus
from .models.vehicle import VehiclePowerType
from .permit_rules import CONTRACT_TYPE_MISMATCH, get_secondary_end_time
from .resolver_utils import (
    apply_prepaid_price_change,
    end_permits,
    price_change_total,
)
from .services import kami
from .services.dvv import get_person_info
from .services.mail import (
    PermitEmailType,
    RefundEmailType,
    send_announcement_emails,
    send_permit_email,
    send_refund_email,
    send_vehicle_low_emission_discount_email,
)
from .services.traficom import POWER_TYPE_FALLBACK_NAME
from .utils import (
    ModelDiffer,
    get_end_time,
    get_permit_prices,
    get_user_from_resolver_args,
)
from .validators import clean_email

logger = logging.getLogger("db")
audit_logger = audit.get_audit_logger_adapter(
    "audit",
    {
        "origin": Origin.ADMIN_UI,
        "reason": audit.Reason.ADMIN_SERVICE,
        "event_type": audit.EventType.APP,
    },
    autolog_config={
        "autoactor": get_user_from_resolver_args,
        "autostatus": True,
        "kwarg_name": "audit_msg",
        "expected_exceptions": (ParkingPermitValidationError,),
    },
)

PARKING_PERMIT_NOT_FOUND = _("Parking permit not found")

query = QueryType()
mutation = MutationType()
PermitDetail = ObjectType("PermitDetailNode")
parking_permit_event_gfk = UnionType("ParkingPermitEventGFK")
datetime_range_scalar = ScalarType("DateTimeRange")
schema_bindables = [
    query,
    mutation,
    PermitDetail,
    parking_permit_event_gfk,
    datetime_range_scalar,
]


def _audit_post_process_paged_search(
    msg,
    return_val,
    obj,
    info,
    page_input,
    *_,
    order_by=None,
    search_params=None,
    **__,
):
    """
    Custom-tailored audit log post-process hook for
    resolvers with the following signature:
    (obj, info, page_input, order_by=None, search_params=None)
     -> {"page_info": dict, "objects": QuerySet}
    """
    try:
        msg.extra = {}
        msg.extra["page_info"] = page_input
        msg.extra["order_by"] = order_by
        msg.extra["search_params"] = search_params
        if return_val:
            msg.extra["page_info"] = return_val.get("page_info")
            msg.target = return_val.get("objects")
    except Exception as e:
        logger.error(
            "Something went wrong during audit message post processing", exc_info=e
        )


def get_permits(page_input, order_by=None, search_params=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)
    if search_params:
        form_data.update(search_params)

    form = PermitSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Permit Search Error: {form.errors}")
        raise SearchError(_("Permit search error"))
    return form.get_paged_queryset()


@datetime_range_scalar.serializer
def serialize_datetime_range(value):
    return value.lower, value.upper


@parking_permit_event_gfk.type_resolver
def resolve_gfk_type(obj, *_):
    if isinstance(obj, Order):
        return "OrderNode"
    if isinstance(obj, Refund):
        return "RefundNode"
    if isinstance(obj, TemporaryVehicle):
        return "TemporaryVehicleNode"
    if isinstance(obj, ParkingPermitExtensionRequest):
        return "ParkingPermitExtensionRequestNode"
    return None


@query.field("currentUserGroups")
@is_authenticated
def resolve_current_user_groups(obj, info):
    user = info.context["request"].user
    return list(
        user.groups.filter(name__in=ParkingPermitGroups.values)
        .order_by("name")
        .values_list("name", flat=True)
    )


@query.field("permits")
@is_preparators
@audit_logger.autolog(
    AuditMsg(
        "Admin searched for permits.",
        operation=audit.Operation.READ,
    ),
    post_process=_audit_post_process_paged_search,
)
def resolve_permits(obj, info, page_input, order_by=None, search_params=None):
    return get_permits(page_input, order_by, search_params)


@query.field("limitedPermits")
@is_inspectors
def resolve_limited_permits(obj, info, page_input, order_by=None, search_params=None):
    # add user role to search params
    search_params.update({"user_role": ParkingPermitGroups.INSPECTORS})
    return get_permits(page_input, order_by, search_params)


@query.field("permitDetail")
@is_preparators
def resolve_permit_detail(obj, info, permit_id):
    return ParkingPermit.objects.get(id=permit_id)


@PermitDetail.field("changeLogs")
def resolve_permit_detail_history(permit, info):
    return ParkingPermitEvent.objects.filter(parking_permit=permit).order_by(
        "-created_at"
    )


@query.field("zones")
@is_customer_service
def resolve_zones(obj, info):
    return ParkingZone.objects.all().order_by("name")


@query.field("zoneByLocation")
@is_customer_service
def resolve_zone_by_location(obj, info, location):
    _location = Point(*location, srid=settings.SRID)
    try:
        return ParkingZone.objects.get_for_location(_location)
    except ParkingZone.DoesNotExist:
        raise ParkingZoneError(_("No parking zone found for the location"))
    except ParkingZone.MultipleObjectsReturned:
        raise ParkingZoneError(_("Multiple parking zones found for the location"))


@query.field("customer")
@is_customer_service
def resolve_customer(obj, info, **data):
    query_params = data.get("query")
    customer = None

    if national_id_number := query_params.get("national_id_number"):
        logger.info("Searching customer from DVV...")
        if customer := get_person_info(national_id_number):
            if primary_address := customer.get("primary_address"):
                customer["primary_address"] = update_or_create_address(primary_address)
            if other_address := customer.get("other_address"):
                customer["other_address"] = update_or_create_address(other_address)

    if not customer:
        logger.info("Searching customer from DB...")
        customer = Customer.objects.filter(**query_params).first()
        if not customer:
            raise ObjectNotFoundError(_("Customer not found"))

    return customer


@query.field("customers")
@is_customer_service
def resolve_customers(obj, info, page_input, order_by=None, search_params=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)
    if search_params:
        form_data.update(search_params)

    form = CustomerSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Customer search error: {form.errors}")
        raise SearchError(_("Customer search error"))
    return form.get_paged_queryset()


@query.field("vehicle")
@is_customer_service
@audit_logger.autolog(
    AuditMsg(
        "Admin retrieved vehicle.",
        operation=audit.Operation.READ,
        event_type=audit.EventType.TRAFICOM,
    ),
    autotarget=audit.target_return,
)
def resolve_vehicle(obj, info, reg_number: str, national_id_number: str):
    customer, _created = Customer.objects.get_or_create(
        national_id_number=national_id_number.upper()
    )

    vehicle = customer.fetch_vehicle_detail(reg_number)
    if not settings.TRAFICOM_CHECK:
        return vehicle

    is_user_of_vehicle = customer.is_user_of_vehicle(vehicle)
    if not is_user_of_vehicle:
        raise TraficomFetchVehicleError(
            _("Owner/holder data of a vehicle could not be verified")
        )

    return vehicle


def update_or_create_address(address_info):
    if not address_info:
        return None
    defaults = {
        "city": address_info.get("city", "") or "",
        "city_sv": address_info.get("city_sv", "") or "",
        "postal_code": address_info["postal_code"],
        "street_name": address_info["street_name"],
        "street_name_sv": address_info.get("street_name_sv", "") or "",
        "street_number": address_info["street_number"],
    }
    # An omitted location keeps existing coordinates; an explicit None clears them.
    if "location" in address_info:
        location = address_info["location"]
        defaults["location"] = (
            Point(*location, srid=settings.SRID) if location is not None else None
        )
    address_obj = Address.objects.update_or_create(
        postal_code=address_info["postal_code"],
        street_name__iexact=address_info["street_name"],
        street_number__iexact=address_info["street_number"],
        defaults=defaults,
        create_defaults={"location": None, **defaults},
    )
    return address_obj[0]


def update_or_create_customer(customer_info):
    if customer_info["address_security_ban"]:
        customer_info.pop("first_name", None)
        customer_info.pop("last_name", None)
        customer_info.pop("primary_address", None)
        customer_info.pop("other_address", None)

    try:
        email = clean_email(customer_info["email"])
    except ValidationError:
        raise InvalidEmailError(_("Invalid email address"))

    customer_data = {
        "first_name": customer_info.get("first_name", ""),
        "last_name": customer_info.get("last_name", ""),
        "email": email,
        "phone_number": customer_info["phone_number"],
        "address_security_ban": customer_info["address_security_ban"],
        "driver_license_checked": customer_info["driver_license_checked"],
    }

    primary_address = customer_info.get("primary_address")
    other_address = customer_info.get("other_address")

    if not customer_info["address_security_ban"] and (
        not primary_address and not other_address
    ):
        raise AddressError(
            _("Customer without address security ban must have one address selected")
        )

    if primary_address:
        customer_data["primary_address"] = update_or_create_address(primary_address)
        customer_data["primary_address_apartment"] = customer_info.get(
            "primary_address_apartment"
        )
        customer_data["primary_address_apartment_sv"] = customer_info.get(
            "primary_address_apartment"
        )

    if other_address:
        customer_data["other_address"] = update_or_create_address(other_address)
        customer_data["other_address_apartment"] = customer_info.get(
            "other_address_apartment"
        )
        customer_data["other_address_apartment_sv"] = customer_info.get(
            "other_address_apartment"
        )

    national_id_number = customer_info["national_id_number"].upper()

    return Customer.objects.update_or_create(
        national_id_number=national_id_number, defaults=customer_data
    )[0]


def update_or_create_vehicle(vehicle_info):
    if vehicle_info["power_type"] is None:
        power_type, _power_type_created = VehiclePowerType.objects.get_or_create(
            identifier="01", defaults={"name": "Bensin"}
        )
    else:
        try:
            power_type = VehiclePowerType.objects.get(
                identifier=vehicle_info["power_type"]["identifier"]
            )
        except VehiclePowerType.DoesNotExist:
            raise ObjectNotFoundError(_("Vehicle power type not found"))

    registration_number = (
        vehicle_info["registration_number"].upper()
        if vehicle_info["registration_number"]
        else None
    )

    vehicle_data = {
        "registration_number": registration_number,
        "manufacturer": vehicle_info["manufacturer"],
        "model": vehicle_info["model"],
        "consent_low_emission_accepted": vehicle_info["consent_low_emission_accepted"],
        "serial_number": vehicle_info["serial_number"],
        "vehicle_class": vehicle_info["vehicle_class"],
        "power_type": power_type,
    }
    return Vehicle.objects.update_or_create(
        registration_number=registration_number, defaults=vehicle_data
    )[0]


def update_or_create_customer_address(customer_info, permit_address):
    primary_address = None
    other_address = None
    primary_address_info = customer_info.get("primary_address")
    if primary_address_info:
        primary_address = update_or_create_address(primary_address_info)

    other_address_info = customer_info.get("other_address")
    if other_address_info:
        other_address = update_or_create_address(other_address_info)

    if (
        primary_address
        and permit_address
        and primary_address.zone == permit_address.zone
    ):
        return primary_address
    elif other_address and permit_address and other_address.zone == permit_address.zone:
        return other_address
    else:
        raise AddressError(_("Permit address does not have a valid zone"))


def extract_street_number(input):
    street_number_regex = re.compile(r"\d+")
    street_number = street_number_regex.search(input)
    return street_number.group(0) if street_number else None


@query.field("addressSearch")
def resolve_address_search(obj, info, search_input):
    return kami.search_address(search_text=search_input)


def _get_resident_permit_end_time(
    start_time, month_count, active_permits, active_permits_count
):
    end_time = get_end_time(start_time, month_count)
    if active_permits_count > 0:
        primary = active_permits.get(primary_vehicle=True)
        end_time = get_secondary_end_time(start_time, month_count, primary)
        ParkingPermit(
            primary_vehicle=False,
            start_time=start_time,
            end_time=end_time,
            month_count=month_count,
            contract_type=ContractType.FIXED_PERIOD,
        ).validate_purchase(primary)
    return end_time


def _validate_resident_permit_address(permit, active_permit):
    address_info = permit.get("address", None)
    if address_info:
        street_name = address_info["street_name"]
        street_number = address_info["street_number"]
        active_permit_address = active_permit.address
        if street_name != active_permit_address.street_name or extract_street_number(
            street_number
        ) != extract_street_number(active_permit_address.street_number):
            raise CreatePermitError(
                _(
                    "Cannot create permit. User already has a valid "
                    "existing permit in other address %(address)s."
                )
                % {"address": str(active_permit_address)}
            )


def _validate_resident_permit_zone(parking_zone, active_permit):
    active_parking_zone = active_permit.parking_zone
    if parking_zone != active_parking_zone:
        raise CreatePermitError(
            _(
                "Cannot create permit. User already has a valid "
                "existing permit in zone %(parking_zone)s."
            )
            % {"parking_zone": active_parking_zone.name}
        )


def _get_resident_permit_status(permit):
    permit_status = permit.get("status")
    if permit_status not in [
        ParkingPermitStatus.DRAFT,
        ParkingPermitStatus.PRELIMINARY,
        ParkingPermitStatus.VALID,
    ]:
        permit_status = ParkingPermitStatus.VALID
    return permit_status


def _get_existing_resident_draft_permit_id(customer, permit_id, registration_number):
    draft_permits = customer.permits.fixed_period().filter(
        vehicle__registration_number=registration_number,
        status__in=[ParkingPermitStatus.DRAFT, ParkingPermitStatus.PRELIMINARY],
    )
    if draft_permits.exists():
        permit_id = draft_permits.first().id
    return permit_id


def _handle_created_resident_permit(
    parking_permit, permit_created, permit_status, request
):
    if (
        permit_status == ParkingPermitStatus.DRAFT
        or permit_status == ParkingPermitStatus.PRELIMINARY
    ):
        if permit_created:
            ParkingPermitEventFactory.make_create_draft_permit_event(
                parking_permit, created_by=request.user
            )
        else:
            ParkingPermitEventFactory.make_update_draft_permit_event(
                parking_permit, created_by=request.user
            )

    # when creating from Admin UI and permit status is valid,
    # it's considered the payment is completed
    # and the order status should be confirmed
    if permit_status == ParkingPermitStatus.VALID:
        ParkingPermitEventFactory.make_create_permit_event(
            parking_permit, created_by=request.user
        )
        Order.objects.create_for_permits(
            [parking_permit], status=OrderStatus.CONFIRMED, user=request.user
        )
        sync_with_parkkihubi(parking_permit)
        send_permit_email(PermitEmailType.CREATED, parking_permit)
        if (
            parking_permit.consent_low_emission_accepted
            and parking_permit.vehicle.is_low_emission
        ):
            send_vehicle_low_emission_discount_email(
                PermitEmailType.VEHICLE_LOW_EMISSION_DISCOUNT_ACTIVATED, parking_permit
            )


@mutation.field("createResidentPermit")
@is_customer_service
@audit_logger.autolog(
    AuditMsg(
        "Admin created resident permit.",
        operation=audit.Operation.CREATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_create_resident_permit(obj, info, permit, audit_msg: AuditMsg = None):
    customer_info = permit["customer"]
    security_ban = customer_info.get("address_security_ban", False)
    national_id_number = customer_info["national_id_number"]
    if not national_id_number:
        customer_info["national_id_number"] = generate_ssn()

    # Match customer checkout's lock order before updating any shared addresses.
    Customer.objects.select_for_update(no_key=True).filter(
        national_id_number=customer_info["national_id_number"].upper()
    ).only("pk").first()
    customer = update_or_create_customer(customer_info)
    active_permits = customer.active_permits
    active_permits_count = active_permits.count()
    if active_permits_count >= 2:
        raise PermitLimitExceededError(_("Cannot create more than 2 permits"))

    if customer.permits.current().open_ended().exists():
        raise CreatePermitError(
            _(
                "Creating a fixed-period permit is not allowed "
                "when the first permit is open-ended"
            )
        )

    vehicle_info = permit["vehicle"]
    registration_number = (
        vehicle_info["registration_number"].upper()
        if vehicle_info["registration_number"]
        else None
    )
    if not registration_number:
        raise CreatePermitError(
            _("Vehicle registration number is mandatory for the permit")
        )

    valid_permit_exists = active_permits.filter(
        vehicle__registration_number=registration_number
    ).exists()
    if valid_permit_exists:
        raise CreatePermitError(
            _("User already has a valid permit for the given vehicle.")
        )

    start_time = isoparse(permit["start_time"])
    month_count = permit["month_count"]
    end_time = _get_resident_permit_end_time(
        start_time, month_count, active_permits, active_permits_count
    )

    vehicle = update_or_create_vehicle(vehicle_info)

    if active_permits_count == 1:
        _validate_resident_permit_address(permit, active_permits[0])

    permit_address = update_or_create_address(permit.get("address", None))
    if not security_ban:
        update_or_create_customer_address(customer_info, permit_address=permit_address)

    parking_zone = ParkingZone.objects.get(name=permit["zone"])
    if active_permits_count == 1:
        _validate_resident_permit_zone(parking_zone, active_permits[0])

    permit_status = _get_resident_permit_status(permit)

    permit_id = permit.get("id")
    # always update existing draft permit if it exists for the given vehicle
    permit_id = _get_existing_resident_draft_permit_id(
        customer, permit_id, registration_number
    )

    primary_vehicle = active_permits_count == 0
    # only create a new permit when it doesn't exist
    parking_permit, permit_created = ParkingPermit.objects.update_or_create(
        pk=permit_id,
        defaults={
            "contract_type": ContractType.FIXED_PERIOD,
            "customer": customer,
            "vehicle": vehicle,
            "parking_zone": parking_zone,
            "status": permit_status,
            "start_time": start_time,
            "month_count": month_count,
            "end_time": end_time,
            "description": permit.get("description"),
            "address": permit_address if not security_ban else None,
            "address_apartment": permit.get("address_apartment"),
            "address_apartment_sv": permit.get("address_apartment"),
            "primary_vehicle": primary_vehicle,
            "bypass_traficom_validation": permit.get(
                "bypass_traficom_validation", False
            ),
        },
    )

    audit_msg.target = parking_permit
    request = info.context["request"]
    _handle_created_resident_permit(
        parking_permit, permit_created, permit_status, request
    )

    return {"success": True, "permit": parking_permit}


@query.field("permitPrices")
@is_customer_service
@transaction.atomic
def resolve_permit_prices(obj, info, permit, is_secondary):
    parking_zone = ParkingZone.objects.get(name=permit["zone"])
    vehicle_info = permit["vehicle"]

    if vehicle_info["power_type"] is None:
        power_type, _power_type_created = VehiclePowerType.objects.get_or_create(
            identifier="01", defaults={"name": "Bensin"}
        )
    else:
        power_type, _power_type_created = VehiclePowerType.objects.get_or_create(
            identifier=vehicle_info["power_type"]["identifier"],
            defaults={
                "name": vehicle_info["power_type"].get("name")
                or POWER_TYPE_FALLBACK_NAME
            },
        )

    is_low_emission = is_low_emission_vehicle(power_type)

    start_time = tz.localtime(isoparse(permit["start_time"]))
    permit_start_date = start_time.date()
    end_time = get_end_time(start_time, permit["month_count"])
    permit_end_date = end_time.date()
    if is_secondary:
        active_permits = Customer.objects.get(
            national_id_number=permit.get("customer").get("national_id_number")
        ).active_permits
        primary = active_permits.get(primary_vehicle=True)
        end_time = get_secondary_end_time(start_time, permit["month_count"], primary)
        permit_end_date = end_time.date()
        ParkingPermit(
            primary_vehicle=False,
            start_time=start_time,
            end_time=end_time,
            month_count=permit["month_count"],
            contract_type=ContractType.FIXED_PERIOD,
        ).validate_purchase(primary)

    return get_permit_prices(
        parking_zone=parking_zone,
        is_low_emission_vehicle=is_low_emission,
        is_secondary_permit=is_secondary,
        permit_start_date=permit_start_date,
        permit_end_date=permit_end_date,
    )


@query.field("permitPriceChangeList")
@is_customer_service
@transaction.atomic
def resolve_permit_price_change_list(obj, info, permit_id, permit_info):
    try:
        permit = ParkingPermit.objects.get(id=permit_id)
    except ParkingPermit.DoesNotExist:
        raise ObjectNotFoundError(PARKING_PERMIT_NOT_FOUND)

    if (
        permit.customer.national_id_number
        != permit_info["customer"]["national_id_number"]
    ):
        raise UpdatePermitError(_("Cannot change the customer of the permit"))
    if permit.has_conflicting_contract_type():
        raise UpdatePermitError(CONTRACT_TYPE_MISMATCH)
    power_type = permit_info["vehicle"].get("power_type") or {}
    is_low_emission = VehiclePowerType(
        identifier=power_type.get("identifier")
    ).is_electric
    zone = ParkingZone.objects.get(name=permit_info["zone"])
    changes = resident_price_changes(permit, zone, is_low_emission)
    return [line for quote in changes.values() for line in quote]


def resident_price_changes(permit, zone, is_low_emission):
    """Quote prepaid fixed-period edits. Talpa requests subscription prices."""
    affected = []
    if permit.is_fixed_period and permit.status not in (
        ParkingPermitStatus.DRAFT,
        ParkingPermitStatus.PRELIMINARY,
    ):
        affected.append(permit)
    if zone.pk != permit.parking_zone_id:
        affected.extend(
            permit.customer.active_permits.fixed_period().exclude(pk=permit.pk)
        )
    if any(
        other.status == ParkingPermitStatus.PAYMENT_IN_PROGRESS for other in affected
    ):
        raise UpdatePermitError(_("Resolve the pending checkout and retry the change."))
    if any(not other.is_valid for other in affected):
        raise UpdatePermitError(_("Permit is not valid for a price change"))
    return {
        other.pk: other.get_price_change_list(
            new_zone=zone,
            is_low_emission=is_low_emission
            if other.pk == permit.pk
            else other.vehicle.is_low_emission,
        )
        for other in affected
    }


def _get_resident_permit_for_update(permit_id):
    try:
        permit = ParkingPermit.objects.get(id=permit_id)
    except ParkingPermit.DoesNotExist:
        raise ObjectNotFoundError(PARKING_PERMIT_NOT_FOUND)
    return permit


def _validate_resident_permit_update(permit, customer_info, permit_info):
    national_id_number = customer_info["national_id_number"]
    if not national_id_number:
        raise UpdatePermitError(
            _("Customer national id number is mandatory for the permit")
        )
    if permit.customer.national_id_number != national_id_number:
        raise UpdatePermitError(_("Cannot change the customer of the permit"))

    vehicle_info = permit_info["vehicle"]
    registration_number = (
        vehicle_info["registration_number"].upper()
        if vehicle_info["registration_number"]
        else None
    )
    if not registration_number:
        raise UpdatePermitError(
            _("Vehicle registration number is mandatory for the permit")
        )
    return registration_number, vehicle_info


def _lock_resident_permit_update(permit, permit_id, registration_number):
    Customer.objects.select_for_update(no_key=True).get(pk=permit.customer_id)
    if permit.has_conflicting_contract_type():
        raise UpdatePermitError(CONTRACT_TYPE_MISMATCH)
    active_permits = permit.customer.active_permits.select_for_update().order_by("pk")
    # Zone edits may reprice both permits. Lock them in the same order as checkout.
    for active_permit in active_permits:
        if active_permit.pk == permit.pk:
            permit = active_permit
    has_valid_permit = (
        active_permits.filter(vehicle__registration_number=registration_number)
        .exclude(id=permit_id)
        .exists()
    )
    if has_valid_permit:
        raise UpdatePermitError(
            _("User already has a valid other permit for the given vehicle.")
        )
    return permit, active_permits


def _prepare_resident_permit_update(
    permit,
    permit_info,
    customer_info,
    security_ban,
    active_permits,
    registration_number,
):
    vehicle_changed = False
    previous_permit = None
    previous_vehicle_registration_number = permit.vehicle.registration_number
    if registration_number != previous_vehicle_registration_number:
        previous_permit = deepcopy(permit)
        vehicle_changed = True

    address_changed = False
    previous_address_id = permit.address.id if permit.address else None
    new_zone = ParkingZone.objects.get(name=permit_info.get("zone"))
    zone_changed = new_zone.pk != permit.parking_zone_id
    if zone_changed and any(
        p.status == ParkingPermitStatus.PAYMENT_IN_PROGRESS for p in active_permits
    ):
        raise UpdatePermitError(_("Resolve the pending checkout and retry the change."))
    permit_address = update_or_create_address(permit_info.get("address", None))
    if not security_ban:
        update_or_create_customer_address(customer_info, permit_address=permit_address)
    if (previous_address_id and not permit_address) or (
        permit_address and permit_address.id != previous_address_id
    ):
        address_changed = True

    # Staff may change the vehicle and address also during the renewal period
    # of open-ended permits. The next period already charged by Talpa keeps
    # the price based on the details valid before the change.

    # clear vehicle_changed and address_changed flags
    if vehicle_changed:
        permit.vehicle_changed = False
        permit.vehicle_changed_date = None
        permit.save()

    if address_changed:
        permit.address_changed = False
        permit.address_changed_date = None
        permit.save()

    return (
        vehicle_changed,
        previous_permit,
        address_changed,
        permit_address,
        new_zone,
        zone_changed,
    )


def _update_resident_permit_vehicle_and_prices(
    permit, vehicle_info, permit_info, vehicle_changed, new_zone, zone_changed
):
    price_changes = {}
    previous_low_emission = permit.vehicle.is_low_emission
    vehicle = update_or_create_vehicle(vehicle_info)
    vehicle_price_changed = (
        vehicle_changed or previous_low_emission != vehicle.is_low_emission
    )
    if vehicle_price_changed or zone_changed:
        price_changes = resident_price_changes(
            permit, new_zone, vehicle.is_low_emission
        )
    if (
        permit.pk in price_changes
        and permit_info["status"] != ParkingPermitStatus.VALID
    ):
        raise UpdatePermitError(_("Permit is not valid for a price change"))
    customer_total_price_change = price_change_total(price_changes)
    return vehicle, price_changes, customer_total_price_change


def _save_resident_permit_update_fields(
    active_permits,
    new_zone,
    permit_address,
    security_ban,
    bypass_traficom_validation,
):
    # Update permit address and zone for all active permits
    for permit in active_permits:
        permit.parking_zone = new_zone
        permit.address = permit_address if not security_ban else None
        permit.bypass_traficom_validation = bypass_traficom_validation
        permit.save()


def _record_resident_permit_update(permit_id, customer, vehicle, permit_info, request):
    # get updated permit info
    permit = ParkingPermit.objects.get(id=permit_id)

    customer_diff = ModelDiffer.get_diff(
        permit.customer,
        customer,
        fields=EventFields.CUSTOMER,
    )
    vehicle_diff = ModelDiffer.get_diff(
        permit.vehicle,
        vehicle,
        fields=EventFields.VEHICLE,
    )
    with ModelDiffer(permit, fields=EventFields.PERMIT) as permit_diff:
        permit.status = permit_info["status"]
        permit.vehicle = vehicle
        permit.description = permit_info.get("description")
        permit.address_apartment = permit_info.get("address_apartment")
        permit.address_apartment_sv = permit_info.get("address_apartment")
        permit.save()

    ParkingPermitEventFactory.make_update_permit_event(
        permit,
        created_by=request.user,
        changes={**permit_diff, "customer": customer_diff, "vehicle": vehicle_diff},
    )
    # get updated permit info
    permit = ParkingPermit.objects.get(id=permit_id)
    return permit


def _apply_resident_permit_price_change(
    permit,
    customer,
    customer_total_price_change,
    price_changes,
    zone_changed,
    request,
    iban,
    permit_id,
):
    if customer_total_price_change > 0:
        logger.info(f"Creating renewal order for permit: {permit.id}")
        new_order = Order.objects.create_renewal_order(
            customer,
            status=OrderStatus.CONFIRMED,
            payment_type=OrderPaymentType.CASHIER_PAYMENT,
            price_changes=price_changes,
        )
        logger.info(f"Creating renewal order completed: {new_order.id}")
    elif price_changes and (customer_total_price_change < 0 or zone_changed):
        apply_prepaid_price_change(
            customer,
            price_changes,
            request.user,
            iban,
            f"Refund for prepaid permit update: {permit_id}",
        )


def _send_resident_permit_update_notifications(
    permit, active_permits, address_changed, vehicle_changed, previous_permit
):
    if address_changed:
        for active_permit in active_permits.all():
            send_permit_email(PermitEmailType.UPDATED, active_permit)
    else:
        send_permit_email(PermitEmailType.UPDATED, permit)

    if vehicle_changed:
        if previous_permit.vehicle.is_low_emission:
            send_vehicle_low_emission_discount_email(
                PermitEmailType.VEHICLE_LOW_EMISSION_DISCOUNT_DEACTIVATED,
                previous_permit,
            )
        if permit.consent_low_emission_accepted and permit.vehicle.is_low_emission:
            send_vehicle_low_emission_discount_email(
                PermitEmailType.VEHICLE_LOW_EMISSION_DISCOUNT_ACTIVATED, permit
            )


@mutation.field("updateResidentPermit")
@is_customer_service
@audit_logger.autolog(
    AuditMsg(
        "Admin updated resident permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_update_resident_permit(
    obj, info, permit_id, permit_info, iban=None, audit_msg: AuditMsg = None
):
    permit = _get_resident_permit_for_update(permit_id)
    request = info.context["request"]
    audit_msg.target = permit
    customer_info = permit_info["customer"]
    security_ban = customer_info.get("address_security_ban", False)
    registration_number, vehicle_info = _validate_resident_permit_update(
        permit, customer_info, permit_info
    )
    permit, active_permits = _lock_resident_permit_update(
        permit, permit_id, registration_number
    )
    (
        vehicle_changed,
        previous_permit,
        address_changed,
        permit_address,
        new_zone,
        zone_changed,
    ) = _prepare_resident_permit_update(
        permit,
        permit_info,
        customer_info,
        security_ban,
        active_permits,
        registration_number,
    )

    vehicle, price_changes, customer_total_price_change = (
        _update_resident_permit_vehicle_and_prices(
            permit,
            vehicle_info,
            permit_info,
            vehicle_changed,
            new_zone,
            zone_changed,
        )
    )
    customer = update_or_create_customer(customer_info)
    bypass_traficom_validation = permit_info.get("bypass_traficom_validation", False)
    _save_resident_permit_update_fields(
        active_permits,
        new_zone,
        permit_address,
        security_ban,
        bypass_traficom_validation,
    )
    permit = _record_resident_permit_update(
        permit_id, customer, vehicle, permit_info, request
    )
    _apply_resident_permit_price_change(
        permit,
        customer,
        customer_total_price_change,
        price_changes,
        zone_changed,
        request,
        iban,
        permit_id,
    )
    sync_with_parkkihubi(permit)
    _send_resident_permit_update_notifications(
        permit, active_permits, address_changed, vehicle_changed, previous_permit
    )
    return {"success": True}


@query.field("getExtendedPriceList")
@is_customer_service
def resolve_get_extended_permit_price_list(_obj, info, permit_id, month_count):
    """Returns the updated price list for additional months on a fixed period permit."""

    try:
        permit = ParkingPermit.objects.active().get(pk=permit_id)
    except ParkingPermit.DoesNotExist as e:
        raise ObjectNotFoundError from e
    return permit.get_price_list_for_extended_permit(month_count=month_count)


@mutation.field("extendPermit")
@is_customer_service
@audit_logger.autolog(
    AuditMsg(
        "Admin extended resident permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_extend_parking_permit(
    _obj,
    info,
    permit_id,
    month_count,
    audit_msg: AuditMsg = None,
):
    try:
        permit = ParkingPermit.objects.active().get(id=permit_id)
    except ParkingPermit.DoesNotExist as e:
        raise ObjectNotFoundError from e

    audit_msg.target = permit
    if not permit.can_admin_extend_permit:
        raise PermitCanNotBeExtendedError(_("You cannot extend this permit."))

    order = Order.objects.create_for_extended_permit(
        permit,
        month_count,
        status=OrderStatus.CONFIRMED,
        type=OrderType.CREATED,
    )

    ext_request = permit.permit_extension_requests.create(
        order=order,
        month_count=month_count,
    )

    # approve and extend permit immediately
    ext_request.approve()

    sync_with_parkkihubi(permit)

    send_permit_email(PermitEmailType.EXTENDED, ext_request.permit)

    ParkingPermitEventFactory.make_admin_create_ext_request_event(
        ext_request,
        created_by=info.context["request"].user,
    )

    return {"success": True}


def _get_primary_permit_successor(customer, permit):
    successor = None
    if permit.is_open_ended:
        others = list(customer.permits.current().exclude(pk=permit.pk))
        if (
            len(others) == 1
            and others[0].is_open_ended
            and not others[0].primary_vehicle
        ):
            successor = others[0]
    if successor is None and customer.active_permits.count() > 1:
        raise EndPermitError(
            _("Primary permit cannot be ended if customer has two permits")
        )
    return successor


@mutation.field("endPermit")
@is_customer_service
@audit_logger.autolog(
    AuditMsg(
        "Admin ended resident permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_end_permit(
    obj, info, permit_id, end_type, iban=None, audit_msg: AuditMsg = None
):
    request = info.context["request"]
    # Serialize role changes with purchases and other terminations.
    customer = Customer.objects.select_for_update(of=("self",), no_key=True).get(
        permits__pk=permit_id
    )
    permit = customer.permits.get(pk=permit_id)
    audit_msg.target = permit

    successor = None
    if permit.is_open_ended and (
        permit.is_closed
        or (
            end_type == ParkingPermitEndType.AFTER_CURRENT_PERIOD
            and permit.end_type == end_type
            and permit.end_time == permit.current_period_end_time
        )
    ):
        return {"success": True}
    if permit.primary_vehicle:
        successor = _get_primary_permit_successor(customer, permit)

    end_permits(
        request.user,
        permit,
        end_type=end_type,
        iban=iban or "",
        force_end=successor is not None,
    )
    if successor and end_type == ParkingPermitEndType.IMMEDIATELY:
        successor.primary_vehicle = True
        successor.save(update_fields=["primary_vehicle", "modified_at"])
        ParkingPermitEventFactory.make_update_permit_event(
            successor,
            created_by=request.user,
            changes={"primary_vehicle": [False, True]},
        )
    return {"success": True}


@query.field("products")
@is_super_admin
def resolve_products(obj, info, page_input, order_by=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)

    form = ProductSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Product Search Error: {form.errors}")
        raise SearchError(_("Product search error"))
    return form.get_paged_queryset()


@query.field("product")
@is_super_admin
def resolve_product(obj, info, product_id):
    return Product.objects.get(id=product_id)


@mutation.field("updateProduct")
@is_super_admin
@transaction.atomic
def resolve_update_product(obj, info, product_id, product):
    request = info.context["request"]
    zone = ParkingZone.objects.get(name=product["zone"])
    _product = Product.objects.get(id=product_id)
    _product.type = product["type"]
    _product.zone = zone
    _product.unit_price = product["unit_price"]
    _product.unit = product["unit"]
    _product.start_date = product["start_date"]
    _product.end_date = product["end_date"]
    _product.vat_percentage = product["vat_percentage"]
    _product.low_emission_discount_percentage = product[
        "low_emission_discount_percentage"
    ]
    _product.modified_by = request.user
    _product.save()
    _product.create_talpa_product()
    _product.update_talpa_accounting()
    if _product.accounting:
        _product.accounting.modified_by = request.user
        _product.accounting.save()
    return {"success": True}


@mutation.field("deleteProduct")
@is_super_admin
@transaction.atomic
def resolve_delete_product(obj, info, product_id):
    product = Product.objects.get(id=product_id)
    product.delete()
    return {"success": True}


@mutation.field("createProduct")
@is_super_admin
@transaction.atomic
def resolve_create_product(obj, info, product):
    request = info.context["request"]
    zone = ParkingZone.objects.get(name=product["zone"])
    product = Product.objects.create(
        type=product["type"],
        zone=zone,
        unit_price=product["unit_price"],
        unit=product["unit"],
        start_date=product["start_date"],
        end_date=product["end_date"],
        vat=product["vat_percentage"] / 100,
        low_emission_discount=product["low_emission_discount_percentage"] / 100,
        created_by=request.user,
        modified_by=request.user,
    )
    product.create_talpa_product()
    accounting_created = product.create_talpa_accounting()
    if accounting_created:
        product.accounting.created_by = request.user
        product.accounting.modified_by = request.user
        product.accounting.save()
    return {"success": True}


@query.field("refunds")
@is_preparators
@audit_logger.autolog(
    AuditMsg(
        "Admin searched for refunds.",
        operation=audit.Operation.READ,
    ),
    post_process=_audit_post_process_paged_search,
)
def resolve_refunds(obj, info, page_input, order_by=None, search_params=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)
    if search_params:
        form_data.update(search_params)

    form = RefundSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Refund Search Error: {form.errors}")
        raise SearchError(_("Refund search error"))
    return form.get_paged_queryset()


@mutation.field("requestForApproval")
@is_sanctions
def resolve_request_for_approval(obj, info, ids):
    qs = Refund.objects.filter(id__in=ids, status=RefundStatus.OPEN)
    qs.update(status=RefundStatus.REQUEST_FOR_APPROVAL)
    # send emails to customers
    refunds = Refund.objects.filter(
        id__in=ids, status=RefundStatus.REQUEST_FOR_APPROVAL
    ).prefetch_related("orders__customer")
    for refund in refunds:
        send_refund_email(
            RefundEmailType.CREATED,
            refund.orders.first().customer,
            [refund],
        )
    return qs.count()


@mutation.field("acceptRefunds")
@is_sanctions_and_refunds
def resolve_accept_refunds(obj, info, ids):
    request = info.context["request"]
    qs = Refund.objects.filter(id__in=ids, status=RefundStatus.REQUEST_FOR_APPROVAL)
    qs.update(
        status=RefundStatus.ACCEPTED,
        accepted_at=tz.now(),
        accepted_by=request.user,
    )
    accepted_refunds = Refund.objects.filter(
        id__in=ids, status=RefundStatus.ACCEPTED
    ).prefetch_related("orders__customer")
    for refund in accepted_refunds:
        send_refund_email(
            RefundEmailType.ACCEPTED, refund.orders.first().customer, [refund]
        )
    return qs.count()


@query.field("refund")
@is_customer_service
def resolve_refund(obj, info, refund_id):
    try:
        return Refund.objects.get(id=refund_id)
    except Refund.DoesNotExist:
        raise ObjectNotFoundError(_("Refund not found"))


@mutation.field("updateRefund")
@is_customer_service
def resolve_update_refund(obj, info, refund_id, refund):
    request = info.context["request"]
    try:
        r = Refund.objects.get(id=refund_id)
    except Refund.DoesNotExist:
        raise ObjectNotFoundError(_("Refund not found"))

    r.name = refund["name"]
    r.iban = refund["iban"]
    r.modified_by = request.user
    r.save()
    return {"success": True}


@query.field("orders")
@is_preparators
@audit_logger.autolog(
    AuditMsg(
        "Admin searched for orders.",
        operation=audit.Operation.READ,
    ),
    post_process=_audit_post_process_paged_search,
)
def resolve_orders(obj, info, page_input, order_by=None, search_params=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)
    if search_params:
        form_data.update(search_params)

    form = OrderSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Order Search Error: {form.errors}")
        raise SearchError(_("Order search error"))

    return form.get_paged_queryset()


@query.field("addresses")
@is_super_admin
def resolve_addresses(obj, info, page_input, order_by=None, search_params=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)
    if search_params:
        form_data.update(search_params)

    form = AddressSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Address Search Error: {form.errors}")
        raise SearchError(_("Address search error"))
    return form.get_paged_queryset()


@query.field("address")
@is_super_admin
def resolve_address(obj, info, address_id):
    return Address.objects.get(id=address_id)


@mutation.field("updateAddress")
@is_super_admin
@transaction.atomic
def resolve_update_address(obj, info, address_id, address):
    location = Point(*address["location"], srid=settings.SRID)
    _address = Address.objects.get(id=address_id)
    _address.street_name = address["street_name"]
    _address.street_name_sv = address["street_name_sv"]
    _address.street_number = address["street_number"]
    _address.postal_code = address["postal_code"]
    _address.city = address["city"]
    _address.city_sv = address["city_sv"]
    _address.location = location
    try:
        _address.save()
    except IntegrityError:
        raise AddressError(_("This address is already in use"))
    return {"success": True}


@mutation.field("deleteAddress")
@is_super_admin
@transaction.atomic
def resolve_delete_address(obj, info, address_id):
    address = Address.objects.get(id=address_id)
    address.delete()
    return {"success": True}


@mutation.field("createAddress")
@is_super_admin
@transaction.atomic
def resolve_create_address(obj, info, address):
    location = Point(*address["location"], srid=settings.SRID)
    try:
        Address.objects.create(
            street_name=address["street_name"],
            street_name_sv=address["street_name_sv"],
            street_number=address["street_number"],
            postal_code=address["postal_code"],
            city=address["city"],
            city_sv=address["city_sv"],
            location=location,
        )
    except IntegrityError:
        raise AddressError(_("This address is already in use"))
    return {"success": True}


@query.field("announcements")
@is_super_admin
def resolve_announcements(obj, info, page_input, order_by=None):
    form_data = {**page_input}
    if order_by:
        form_data.update(order_by)

    form = AnnouncementSearchForm(form_data)
    if not form.is_valid():
        logger.error(f"Announcement search error: {form.errors}")
        raise SearchError(_("Announcement search error"))
    return form.get_paged_queryset()


@query.field("announcement")
@is_super_admin
def resolve_announcement(obj, info, announcement_id):
    try:
        return Announcement.objects.get(id=announcement_id)
    except Announcement.DoesNotExist:
        raise ObjectNotFoundError(_("Announcement not found"))


def post_create_announcement(announcement: Announcement):
    customer_ids = (
        ParkingPermit.objects.filter(
            parking_zone__in=announcement.parking_zones,
            status=ParkingPermitStatus.VALID,
        )
        .values_list("customer_id", flat=True)
        .order_by("customer")
        .distinct()
    )
    customers = Customer.objects.filter(id__in=customer_ids)
    send_announcement_emails(customers, announcement)


@mutation.field("createAnnouncement")
@is_super_admin
@transaction.atomic
def resolve_create_announcement(obj, info, announcement):
    request = info.context["request"]
    new_announcement = Announcement.objects.create(
        created_by=request.user,
        content_fi=announcement["content_fi"],
        content_en=announcement["content_en"],
        content_sv=announcement["content_sv"],
        subject_en=announcement["subject_en"],
        subject_fi=announcement["subject_fi"],
        subject_sv=announcement["subject_sv"],
    )
    if announcement.get("parking_zones"):
        new_announcement._parking_zones.set(
            ParkingZone.objects.filter(name__in=announcement["parking_zones"])
        )

    return {"success": True}


@mutation.field("addTemporaryVehicle")
@is_customer_service
@audit_logger.autolog(
    AuditMsg(
        "Admin added a temporary vehicle for a permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def add_temporary_vehicle(
    obj,
    info,
    permit_id,
    registration_number,
    start_time,
    end_time,
    audit_msg: AuditMsg = None,
):
    try:
        permit = ParkingPermit.objects.get(id=permit_id)
    except ParkingPermit.DoesNotExist as e:
        raise ObjectNotFoundError(PARKING_PERMIT_NOT_FOUND) from e

    audit_msg.target = permit
    request = info.context["request"]
    CustomerPermit(permit.customer_id).add_temporary_vehicle(
        permit_id,
        registration_number,
        start_time,
        end_time,
        user=request.user,
        check_limit=False,
        check_driving_licence=False,
        use_placeholder_vehicle_on_fetch_error=True,
    )
    return {"success": True}


@mutation.field("removeTemporaryVehicle")
@is_customer_service
@transaction.atomic
def remove_temporary_vehicle(obj, info, permit_id):
    permit = ParkingPermit.objects.get(id=permit_id)
    permit.remove_temporary_vehicle()
    sync_with_parkkihubi(permit)
    send_permit_email(PermitEmailType.TEMP_VEHICLE_DEACTIVATED, permit)
    return {"success": True}
