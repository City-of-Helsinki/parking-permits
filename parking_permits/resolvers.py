import logging
from decimal import Decimal

from ariadne import (
    MutationType,
    QueryType,
    load_schema_from_path,
)
from ariadne.contrib.federation import FederatedObjectType
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

import audit_logger as audit
from audit_logger import AuditMsg
from project.settings import BASE_DIR

from .constants import DEFAULT_VAT, EventFields, Origin
from .customer_permit import CustomerPermit
from .decorators import is_authenticated
from .exceptions import (
    AddressError,
    DuplicatePermitError,
    ObjectNotFoundError,
    OrderCreationFailedError,
    ParkingPermitValidationError,
    ParkingZoneError,
    TraficomFetchVehicleError,
)
from .models import Address, Customer, Vehicle
from .models.order import Order, OrderPaymentType, OrderStatus, OrderType
from .models.parking_permit import (
    ContractType,
    ParkingPermit,
    ParkingPermitEventFactory,
    ParkingPermitStatus,
    ensure_not_in_renewal_period,
)
from .resolver_utils import (
    apply_prepaid_price_change,
    create_refund,
    price_change_total,
)
from .services.dvv import get_addresses
from .services.hel_profile import HelsinkiProfile
from .services.mail import (
    PermitEmailType,
    send_permit_email,
)
from .services.parkkihubi import sync_with_parkkihubi
from .services.traficom import Traficom
from .talpa.order import TalpaOrderManager
from .utils import ModelDiffer, get_user_from_resolver_args, is_valid_city
from .validators import clean_email

logger = logging.getLogger("db")
audit_logger = audit.get_audit_logger_adapter(
    "audit",
    {
        "origin": Origin.WEBSHOP,
        "reason": audit.Reason.SELF_SERVICE,
        "event_type": audit.EventType.APP,
    },
    autolog_config={
        "autoactor": get_user_from_resolver_args,
        "autostatus": True,
        "kwarg_name": "audit_msg",
        "expected_exceptions": (ParkingPermitValidationError,),
    },
)

helsinki_profile_query = load_schema_from_path(
    BASE_DIR / "parking_permits" / "schema" / "helsinki_profile.graphql"
)

query = QueryType()
mutation = MutationType()
address_node = FederatedObjectType("AddressNode")
profile_node = FederatedObjectType("ProfileNode")

schema_bindables = [query, mutation, address_node]

ACTIVE_PERMIT_STATUSES = [
    ParkingPermitStatus.DRAFT,
    ParkingPermitStatus.VALID,
]


def is_valid_address(address):
    return address and is_valid_city(address.get("city"))


@query.field("getPermits")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User retrieved parking permits.",
        operation=audit.Operation.READ,
    ),
    autotarget=audit.target_return,
)
@transaction.atomic
def resolve_customer_permits(_obj, info):
    request = info.context["request"]
    # NOTE: get() actually fetches a *list* of items... and more importantly, also
    # deletes items. And also updates vehicles. So this is not purely a read operation.
    return CustomerPermit(request.user.customer.id).get()


def save_profile_address(address):
    address_obj = Address.objects.update_or_create(
        street_name=address.get("street_name"),
        street_number=address.get("street_number"),
        postal_code=address.get("postal_code"),
        defaults={
            "street_name": address.get("street_name"),
            "street_name_sv": address.get("street_name_sv"),
            "street_number": address.get("street_number"),
            "city": address.get("city"),
            "city_sv": address.get("city_sv"),
            "postal_code": address.get("postal_code"),
            "location": address.get("location"),
        },
    )
    return address_obj[0]


@query.field("profile")
@is_authenticated
@audit_logger.autolog(
    # Note: This resolver either updates or creates a profile,
    # so it's a read operation until a certain point.
    AuditMsg(
        "User retrieved user profile.",
        operation=audit.Operation.READ,
    ),
    autotarget=audit.target_return,
    add_kwarg=True,
)
@transaction.atomic
def resolve_user_profile(_obj, info, *args, audit_msg: AuditMsg = None):
    request = info.context["request"]
    profile = HelsinkiProfile(request)
    customer = profile.get_customer()
    try:
        email = clean_email(customer.get("email"))
    except ValidationError:
        logger.warning("Ignoring invalid email address from Helsinki profile")
        email = ""
    # Keep the stored email if the profile has no (valid) one
    if email:
        customer["email"] = email
    else:
        customer.pop("email", None)

    if not settings.DVV_UPDATE_USER_PROFILE_DATA:
        audit_msg.operation = audit.Operation.READ
        audit_msg.message = "User profile was read automatically."
        return Customer.objects.get(
            national_id_number=customer.get("national_id_number")
        )

    primary_address_data, other_address_data = get_addresses(
        customer.get("national_id_number")
    )
    primary_address = (
        save_profile_address(primary_address_data)
        if is_valid_address(primary_address_data)
        else None
    )
    other_address = (
        save_profile_address(other_address_data)
        if is_valid_address(other_address_data)
        else None
    )

    customer_obj, created = Customer.objects.update_or_create(
        national_id_number=customer.get("national_id_number"),
        defaults={
            "user": request.user,
            **customer,
            "primary_address": primary_address,
            "other_address": other_address,
            "primary_address_apartment": (
                primary_address_data.get("apartment")
                if is_valid_address(primary_address_data)
                else None
            ),
            "primary_address_apartment_sv": (
                primary_address_data.get("apartment_sv")
                if is_valid_address(primary_address_data)
                else None
            ),
            "other_address_apartment": (
                other_address_data.get("apartment")
                if is_valid_address(other_address_data)
                else None
            ),
            "other_address_apartment_sv": (
                other_address_data.get("apartment_sv")
                if is_valid_address(other_address_data)
                else None
            ),
        },
    )

    if created:
        audit_msg.operation = audit.Operation.CREATE
        audit_msg.message = "User profile was created automatically."
    else:
        audit_msg.operation = audit.Operation.UPDATE
        audit_msg.message = "User profile was updated automatically."

    return customer_obj


@mutation.field("updateLanguage")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User updated language.",
        operation=audit.Operation.UPDATE,
    ),
    autotarget=audit.target_return,
)
@transaction.atomic
def resolve_update_language(_obj, info, lang):
    request = info.context["request"]
    customer = request.user.customer
    customer.language = lang
    customer.save()
    return customer


@address_node.field("primary")
@transaction.atomic
def resolve_address_primary(address, info):
    address_node_path_key = info.path.prev.key
    if address_node_path_key == "otherAddress":
        return False
    return True


def validate_customer_address(customer, address_id):
    """Check if the given address a valid customer address

    Customers can only update the permits to their only addresses,
    i.e. either the primary address or the other address
    """
    addr_ids = [customer.primary_address_id, customer.other_address_id]

    allowed_addr_ids = [str(addr_id) for addr_id in addr_ids if addr_id is not None]
    if address_id not in allowed_addr_ids:
        logger.error("Not a valid customer address")
        raise AddressError(_("Not a valid customer address"))

    try:
        return Address.objects.get(id=address_id)
    except Address.DoesNotExist:
        logger.error(f"updatePermitsAddress: address with id {address_id} not found")
        raise ObjectNotFoundError(_("Address not found"))


@query.field("getVehiclePriceChanges")
@is_authenticated
def resolve_get_vehicle_price_changes(_obj, info, permit_id, is_low_emission):
    try:
        permit = ParkingPermit.objects.get(
            pk=permit_id, customer=info.context["request"].user.customer
        )
    except ParkingPermit.DoesNotExist as exc:
        raise ObjectNotFoundError(_("Permit not found")) from exc
    ensure_not_in_renewal_period([permit])
    return permit.get_price_change_list(
        new_zone=permit.parking_zone, is_low_emission=is_low_emission
    )


@query.field("getUpdateAddressPriceChanges")
@is_authenticated
@transaction.atomic
def resolve_get_update_address_price_changes(_obj, info, address_id):
    customer = info.context["request"].user.customer
    address = validate_customer_address(customer, address_id)
    new_zone = address.zone

    permits = ParkingPermit.objects.active().filter(customer=customer)
    if len(permits) == 0:
        logger.error(f"No active permits for the customer: {customer}")
        raise ObjectNotFoundError(_("No active permits for the customer"))
    ensure_not_in_renewal_period(permits)

    permit_price_changes = []
    for permit in permits:
        permit_price_changes.append(
            {
                "permit": permit,
                "price_changes": permit.get_price_change_list(
                    new_zone=new_zone,
                    is_low_emission=permit.vehicle.is_low_emission,
                ),
            }
        )
    return permit_price_changes


@query.field("getExtendedPriceList")
@is_authenticated
def resolve_get_extended_permit_price_list(_obj, info, permit_id, month_count):
    """Returns the updated price list for additional months on a fixed period permit."""

    customer = info.context["request"].user.customer
    try:
        permit = (
            ParkingPermit.objects.active().filter(customer=customer).get(pk=permit_id)
        )
    except ParkingPermit.DoesNotExist:
        raise ObjectNotFoundError(_("Permit not found"))

    return permit.get_price_list_for_extended_permit(month_count=month_count)


@mutation.field("deleteParkingPermit")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User deleted parking permit.",
        operation=audit.Operation.DELETE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_delete_parking_permit(_obj, info, permit_id, audit_msg: AuditMsg = None):
    # To avoid a database hit, we generate the target manually for the audit message.
    audit_msg.target = audit.ModelWithId(ParkingPermit, permit_id)
    request = info.context["request"]
    return CustomerPermit(request.user.customer.id).delete(permit_id)


@mutation.field("createParkingPermit")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User created parking permit.",
        operation=audit.Operation.CREATE,
    ),
    autotarget=audit.target_return,
)
@transaction.atomic
def resolve_create_parking_permit(_obj, info, address_id, registration):
    request = info.context["request"]
    return CustomerPermit(request.user.customer.id).create(address_id, registration)


@mutation.field("extendParkingPermit")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User extended parking permit.",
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
    user = info.context["request"].user

    ext_request = CustomerPermit(user.customer.id).create_permit_extension_request(
        permit_id,
        month_count,
    )

    ParkingPermitEventFactory.make_customer_create_ext_request_event(
        ext_request,
        created_by=user,
    )

    checkout_url = TalpaOrderManager.send_to_talpa(ext_request.order, ext_request)
    audit_msg.target = checkout_url
    return {"checkout_url": checkout_url}


@mutation.field("updateParkingPermit")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User updated parking permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_update_parking_permit(
    _obj, info, input, permit_id=None, audit_msg: AuditMsg = None
):
    # This will get overwritten on a happy day scenario.
    audit_msg.target = [audit.ModelWithId(ParkingPermit, permit_id)]

    request = info.context["request"]
    results = CustomerPermit(request.user.customer.id).update(input, permit_id)
    audit_msg.target = results

    return results


@mutation.field("endParkingPermit")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User ended parking permits.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_end_permit(
    _obj, info, permit_ids, end_type, iban=None, audit_msg: AuditMsg = None
):
    audit_msg.target = [
        audit.ModelWithId(ParkingPermit, permit_id) for permit_id in permit_ids
    ]
    request = info.context["request"]
    return CustomerPermit(request.user.customer.id).end(
        permit_ids, end_type, iban, request.user
    )


@mutation.field("getVehicleInformation")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User retrieved vehicle information.",
        operation=audit.Operation.READ,
    ),
    autotarget=audit.target_return,
)
@transaction.atomic
def resolve_get_vehicle_information(_obj, info, registration):
    request = info.context["request"]
    vehicle = Traficom().fetch_vehicle_details(registration_number=registration)
    customer = request.user.customer
    is_user_of_vehicle = customer.is_user_of_vehicle(vehicle)
    if not is_user_of_vehicle:
        raise TraficomFetchVehicleError(
            _("Owner/holder data of a vehicle could not be verified")
        )

    has_valid_licence = customer.has_valid_driving_licence_for_vehicle(vehicle)
    if not has_valid_licence:
        raise TraficomFetchVehicleError(
            _("Customer does not have a valid driving licence")
        )
    return vehicle


def _validate_permit_vehicle_update(permit):
    if permit.is_fixed_period and not permit.is_valid:
        raise ParkingPermitValidationError(_("Permit is not valid for a price change"))
    ensure_not_in_renewal_period([permit])


def _save_vehicle_for_permit_price_change(
    permit, customer, permit_id, vehicle_id, new_vehicle, is_higher_price
):
    if is_higher_price:
        # Changing only the next_vehicle-field avoids the duplicate detection
        # in ParkingPermit.save() => validate that we are not introducing a duplicate:
        non_duplicable_statuses = [
            ParkingPermitStatus.VALID,
            ParkingPermitStatus.PAYMENT_IN_PROGRESS,
            ParkingPermitStatus.DRAFT,
            ParkingPermitStatus.PRELIMINARY,
        ]
        duplicate_query = ParkingPermit.objects.filter(
            customer=customer, vehicle_id=vehicle_id, status__in=non_duplicable_statuses
        ).exclude(id=permit_id)
        if duplicate_query.exists():
            raise DuplicatePermitError(_("Permit for a given vehicle already exist."))

        permit.next_vehicle = new_vehicle
    else:
        permit.vehicle = new_vehicle
    permit.save()


def _create_vehicle_change_checkout(customer, changes, request):
    new_order = Order.objects.create_renewal_order(
        customer,
        status=OrderStatus.CONFIRMED,
        price_changes=changes,
        order_type=OrderType.VEHICLE_CHANGED,
        payment_type=OrderPaymentType.ONLINE_PAYMENT,
        user=request.user,
        create_renew_order_event=True,
    )
    return TalpaOrderManager.send_to_talpa(new_order)


def _create_vehicle_change_refunds(
    permit, latest_order, price_change_list, new_vehicle, request, iban
):
    refunds = []
    for item in price_change_list:
        amount = item["price_change"] * item["month_count"]
        refund = create_refund(
            user=request.user,
            permits=[permit],
            orders=[latest_order],
            amount=Decimal(abs(amount)),
            iban=iban if iban else "",
            vat=(
                item["price_change_vat_percent"] / 100
                if item["price_change_vat_percent"]
                else DEFAULT_VAT
            ),
            description=f"Refund for updating permits, "
            f"customer switched vehicle to: {new_vehicle}",
        )
        refunds.append(refund)
        logger.info(f"Refund for updating permits created: {refund}")


def _handle_permit_vehicle_price_change(
    customer,
    permit,
    new_vehicle,
    price_change_list,
    permit_total_price_change,
    changes,
    is_higher_price,
    request,
    iban,
):
    checkout_url = None
    talpa_order_created = False
    if permit_total_price_change:
        latest_order = permit.latest_order
        if is_higher_price:
            """New price is higher: generate a checkout request"""
            checkout_url = _create_vehicle_change_checkout(customer, changes, request)
            permit.status = ParkingPermitStatus.PAYMENT_IN_PROGRESS
            talpa_order_created = True
        elif permit.is_fixed_period:
            apply_prepaid_price_change(
                customer,
                changes,
                request.user,
                iban,
                f"Refund for switching permit vehicle to {new_vehicle}",
            )
        else:
            """New price is lower: generate refunds"""
            _create_vehicle_change_refunds(
                permit, latest_order, price_change_list, new_vehicle, request, iban
            )
    return checkout_url, talpa_order_created


@mutation.field("updatePermitVehicle")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User changed parking permit's vehicle.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_update_permit_vehicle(
    _obj,
    info,
    permit_id,
    vehicle_id,
    consent_low_emission_accepted=False,
    iban=None,
    audit_msg: AuditMsg = None,
):
    request = info.context["request"]
    customer = request.user.customer
    permit = ParkingPermit.objects.select_for_update().get(
        id=permit_id, customer=customer
    )
    _validate_permit_vehicle_update(permit)
    old_registration_number = permit.vehicle.registration_number

    audit_msg.target = permit
    checkout_url = None
    talpa_order_created = False
    new_vehicle = Vehicle.objects.get(id=vehicle_id)
    new_vehicle.consent_low_emission_accepted = consent_low_emission_accepted
    new_vehicle.save()

    price_change_list = permit.get_price_change_list(
        new_zone=permit.parking_zone,
        is_low_emission=new_vehicle.is_low_emission,
    )
    permit_total_price_change = sum(
        [item["price_change"] * item["month_count"] for item in price_change_list]
    )

    is_higher_price = permit_total_price_change > 0

    _save_vehicle_for_permit_price_change(
        permit, customer, permit_id, vehicle_id, new_vehicle, is_higher_price
    )

    changes = {permit.pk: price_change_list} if permit.is_fixed_period else None
    checkout_url, talpa_order_created = _handle_permit_vehicle_price_change(
        customer,
        permit,
        new_vehicle,
        price_change_list,
        permit_total_price_change,
        changes,
        is_higher_price,
        request,
        iban,
    )

    permit.vehicle_changed = False
    permit.vehicle_changed_date = None
    permit.bypass_traficom_validation = False
    permit.save()

    ParkingPermitEventFactory.make_update_permit_event(
        permit,
        created_by=request.user,
        changes={"vehicle": [old_registration_number, new_vehicle.registration_number]},
    )

    if permit.contract_type == ContractType.OPEN_ENDED or not talpa_order_created:
        sync_with_parkkihubi(permit)
        send_permit_email(PermitEmailType.UPDATED, permit)

    return {
        "checkout_url": checkout_url,
        "refund_created": permit_total_price_change < 0,
    }


@mutation.field("createOrder")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User created an order for permits.",
        operation=audit.Operation.CREATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_create_order(_obj, info, audit_msg: AuditMsg = None):
    request = info.context["request"]
    customer = Customer.objects.select_for_update(no_key=True).get(
        pk=request.user.customer.pk
    )
    permits = list(
        ParkingPermit.objects.select_for_update()
        .filter(
            customer=customer,
            status__in=[ParkingPermitStatus.DRAFT, ParkingPermitStatus.PRELIMINARY],
        )
        .order_by("pk")
    )
    if not permits:
        raise OrderCreationFailedError(_("No draft permits found to create order"))
    order = Order.objects.create_for_permits(permits, user=request.user)
    ParkingPermit.objects.filter(pk__in=[permit.pk for permit in permits]).update(
        status=ParkingPermitStatus.PAYMENT_IN_PROGRESS
    )
    audit_msg.target = order
    return {"checkout_url": TalpaOrderManager.send_to_talpa(order)}


@mutation.field("addTemporaryVehicle")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User added a temporary vehicle for a permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_add_temporary_vehicle(
    _obj,
    info,
    permit_id,
    registration,
    start_time,
    end_time,
    audit_msg: AuditMsg = None,
):
    # To avoid a database hit, we generate the target manually for the audit message.
    audit_msg.target = audit.ModelWithId(ParkingPermit, permit_id)
    request = info.context["request"]
    CustomerPermit(request.user.customer.id).add_temporary_vehicle(
        permit_id, registration, start_time, end_time
    )
    return True


@mutation.field("removeTemporaryVehicle")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User removed a temporary vehicle for a permit.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_remove_temporary_vehicle(_obj, info, permit_id, audit_msg: AuditMsg = None):
    # To avoid a database hit, we generate the target manually for the audit message.
    audit_msg.target = audit.ModelWithId(ParkingPermit, permit_id)
    request = info.context["request"]
    return CustomerPermit(request.user.customer.id).remove_temporary_vehicle(permit_id)


def _get_active_permits_for_address_change(customer):
    permits = (
        ParkingPermit.objects.select_for_update()
        .active()
        .filter(customer=customer)
        .order_by("pk")
    )
    if len(permits) == 0:
        logger.error(f"No active permits for the customer: {customer}")
        raise ObjectNotFoundError(_("No active permits for the customer"))
    return permits


def _validate_address_change_permit_zones(customer, permits):
    # check that active permits are all in the same zone
    permit_zone_ids = [permit.parking_zone_id for permit in permits]
    if len(set(permit_zone_ids)) > 1:
        logger.error(
            f"updatePermitsAddress: active permits have conflict "
            f"parking zones. Customer: {customer}"
        )
        raise ParkingZoneError(_("Conflict parking zones for active permits"))


def _clear_address_change_flags(permits):
    for permit in permits:
        permit.address_changed = False
        permit.address_changed_date = None
        permit.save()


def _get_fixed_period_address_price_changes(fixed_period_permits, new_zone):
    if any(not permit.is_valid for permit in fixed_period_permits):
        raise ParkingPermitValidationError(_("Permit is not valid for a price change"))
    changes = {
        permit.pk: permit.get_price_change_list(
            new_zone=new_zone, is_low_emission=permit.vehicle.is_low_emission
        )
        for permit in fixed_period_permits
    }
    return changes, price_change_total(changes)


def _apply_fixed_period_address_change(
    customer,
    fixed_period_permits,
    new_zone,
    address,
    address_apartment,
    address_apartment_sv,
    changes,
    request,
    iban,
):
    old_zone_name = fixed_period_permits[0].parking_zone.name
    fixed_period_permits.update(
        parking_zone=new_zone,
        address=address,
        address_apartment=address_apartment,
        address_apartment_sv=address_apartment_sv,
    )
    for permit in fixed_period_permits:
        ParkingPermitEventFactory.make_update_permit_event(
            permit,
            created_by=request.user,
            changes={"parking_zone": [old_zone_name, new_zone.name]},
        )

    if old_zone_name != new_zone.name:
        apply_prepaid_price_change(
            customer,
            changes,
            request.user,
            iban,
            f"Refund for changing permit address to {address}",
        )


def _schedule_fixed_period_address_change(
    customer,
    fixed_period_permits,
    new_zone,
    address,
    address_apartment,
    address_apartment_sv,
    changes,
    request,
):
    # update permit new zone to next parking zone and
    # use that in price calculation
    fixed_period_permits.update(
        next_parking_zone=new_zone,
        next_address=address,
        next_address_apartment=address_apartment,
        next_address_apartment_sv=address_apartment_sv,
    )
    # if price of the permits goes higher, the customer needs to make
    # extra payments through Talpa before the orders can be set to confirmed
    new_order = Order.objects.create_renewal_order(
        customer,
        status=OrderStatus.DRAFT,
        order_type=OrderType.ADDRESS_CHANGED,
        price_changes=changes,
        payment_type=OrderPaymentType.ONLINE_PAYMENT,
        user=request.user,
        create_renew_order_event=True,
    )
    checkout_url = TalpaOrderManager.send_to_talpa(new_order)
    return checkout_url


def _notify_fixed_period_address_change(permits):
    # Refresh the updated fixed-period permits before syncing and emailing.
    for permit in permits.fixed_period().all():
        sync_with_parkkihubi(permit)
        send_permit_email(PermitEmailType.UPDATED, permit)


def _update_open_ended_permit_addresses(
    permits, new_zone, address, address_apartment, address_apartment_sv, request
):
    # For open ended permits, Talpa gets the updated price for the next month.
    for permit in permits.open_ended().all():
        with ModelDiffer(permit, fields=EventFields.PERMIT) as permit_diff:
            permit.parking_zone = new_zone
            permit.address = address
            permit.address_apartment = address_apartment
            permit.address_apartment_sv = address_apartment_sv
            permit.save()

        ParkingPermitEventFactory.make_update_permit_event(
            permit,
            created_by=request.user,
            changes=permit_diff,
        )

        sync_with_parkkihubi(permit)
        send_permit_email(PermitEmailType.UPDATED, permit)


@mutation.field("changeAddress")
@is_authenticated
@audit_logger.autolog(
    AuditMsg(
        "User changed address.",
        operation=audit.Operation.UPDATE,
    ),
    add_kwarg=True,
)
@transaction.atomic
def resolve_change_address(
    _obj, info, address_id, iban=None, audit_msg: AuditMsg = None
):
    request = info.context["request"]
    customer = request.user.customer
    address = validate_customer_address(customer, address_id)
    if address_id == str(customer.primary_address_id):
        address_apartment = customer.primary_address_apartment
        address_apartment_sv = customer.primary_address_apartment_sv
    else:
        address_apartment = customer.other_address_apartment
        address_apartment_sv = customer.other_address_apartment_sv
    new_zone = address.zone

    permits = _get_active_permits_for_address_change(customer)
    audit_msg.target = permits
    _validate_address_change_permit_zones(customer, permits)
    ensure_not_in_renewal_period(permits)

    response = {"success": True}
    _clear_address_change_flags(permits)

    fixed_period_permits = permits.fixed_period()
    if len(fixed_period_permits) > 0:
        changes, customer_total_price_change = _get_fixed_period_address_price_changes(
            fixed_period_permits, new_zone
        )
        if customer_total_price_change <= 0:
            _apply_fixed_period_address_change(
                customer,
                fixed_period_permits,
                new_zone,
                address,
                address_apartment,
                address_apartment_sv,
                changes,
                request,
                iban,
            )
        if customer_total_price_change > 0:
            response["checkout_url"] = _schedule_fixed_period_address_change(
                customer,
                fixed_period_permits,
                new_zone,
                address,
                address_apartment,
                address_apartment_sv,
                changes,
                request,
            )
            fixed_period_permits.update(status=ParkingPermitStatus.PAYMENT_IN_PROGRESS)
        else:
            _notify_fixed_period_address_change(permits)

    _update_open_ended_permit_addresses(
        permits, new_zone, address, address_apartment, address_apartment_sv, request
    )
    return response
