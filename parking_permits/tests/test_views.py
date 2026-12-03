import datetime
import json
import tomllib
import zoneinfo
from decimal import Decimal
from unittest.mock import patch

import jwt
import pytest
import requests_mock
from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.db import OperationalError, connection
from django.test import override_settings
from django.urls import reverse, reverse_lazy
from django.utils import timezone as tz
from freezegun import freeze_time
from helusers.settings import api_token_auth_settings
from rest_framework.test import APITestCase

from parking_permits.exceptions import TraficomFetchVehicleError
from parking_permits.models.driving_licence import DrivingLicence
from parking_permits.models.order import (
    Order,
    OrderPaymentType,
    OrderStatus,
    OrderType,
    OrderValidator,
    Subscription,
    SubscriptionStatus,
    SubscriptionValidator,
)
from parking_permits.models.parking_permit import (
    ContractType,
    ParkingPermit,
    ParkingPermitEndType,
    ParkingPermitStatus,
)
from parking_permits.models.product import ProductType
from parking_permits.models.refund import Refund, RefundStatus
from parking_permits.models.vehicle import VehicleUser
from parking_permits.tests.factories.customer import CustomerFactory
from parking_permits.tests.factories.order import (
    OrderFactory,
    OrderItemFactory,
    SubscriptionFactory,
)
from parking_permits.tests.factories.parking_permit import ParkingPermitFactory
from parking_permits.tests.factories.permit_extension_request import (
    ParkingPermitExtensionRequestFactory,
)
from parking_permits.tests.factories.product import ProductFactory
from parking_permits.tests.factories.vehicle import (
    VehicleFactory,
    VehiclePowerTypeFactory,
)
from parking_permits.tests.factories.zone import ParkingZoneFactory
from parking_permits.utils import (
    get_end_time,
    get_meta_item,
    get_meta_value,
    to_dict,
)
from users.tests.factories.user import UserFactory

from ..models import Customer
from ..models.common import SourceSystem
from .factories.address import AddressFactory
from .keys import rsa_key

HELSINKI_TZ = zoneinfo.ZoneInfo("Europe/Helsinki")
TIME_FORMAT = "%d.%m.%Y %H:%M"


@pytest.mark.parametrize("url", ["/healthz", "/healthz/"])
def test_healthz_without_database(client, url):
    with patch.object(connection, "cursor", side_effect=OperationalError) as cursor:
        response = client.get(url)

    assert response.status_code == 200
    assert response.content == b""
    cursor.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("url", ["/readiness", "/readiness/"])
def test_readiness(client, settings, url):
    settings.SENTRY_RELEASE = "parking-permits@test-release"
    with (settings.BASE_DIR / "pyproject.toml").open("rb") as pyproject_file:
        version = tomllib.load(pyproject_file)["project"]["version"]

    response = client.get(url)

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "version": version,
        "release": "parking-permits@test-release",
        "database": "ok",
    }


@pytest.mark.parametrize("url", ["/readiness", "/readiness/"])
def test_readiness_database_unavailable(client, settings, url):
    settings.SENTRY_RELEASE = None
    with patch.object(connection, "cursor", side_effect=OperationalError):
        response = client.get(url)

    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert response.json()["database"] == "error"
    assert response.json()["release"] == ""


@pytest.mark.parametrize("url", ["/healthz", "/healthz/", "/readiness", "/readiness/"])
def test_health_endpoints_require_get(client, url):
    response = client.post(url)

    assert response.status_code == 405


def get_validated_order_data(talpa_order_id, talpa_order_item_id):
    return {
        "orderId": talpa_order_id,
        "checkoutUrl": "https://test.com",
        "loggedInCheckoutUrl": "https://test.com",
        "receiptUrl": "https://test.com",
        "items": [
            {
                "orderItemId": talpa_order_item_id,
                "startDate": "2023-06-01T15:46:05.619",
                "priceGross": "45.00",
                "rowPriceTotal": "45.00",
                "vatPercentage": "25.50",
                "quantity": 1,
            }
        ],
    }


def get_validated_subscription_data(
    talpa_subscription_id, talpa_order_id, talpa_order_item_id, permit_id
):
    return {
        "subscriptionId": talpa_subscription_id,
        "meta": [
            {
                "orderId": talpa_order_id,
                "orderItemId": talpa_order_item_id,
                "subscriptionId": talpa_subscription_id,
                "key": "permitId",
                "value": permit_id,
                "visibleInCheckout": False,
            }
        ],
    }


WEBHOOK_VIEW_NAMES = [
    "parking_permits:payment-notify",
    "parking_permits:order-notify",
    "parking_permits:subscription-notify",
]


@pytest.mark.parametrize("view_name", WEBHOOK_VIEW_NAMES)
@pytest.mark.parametrize(
    "api_key",
    [None, "incorrect-key"],
    ids=["missing-key", "incorrect-key"],
)
@pytest.mark.django_db
def test_talpa_webhook_rejects_missing_or_incorrect_api_key(client, view_name, api_key):
    headers = {} if api_key is None else {"HTTP_WEBHOOK_API_KEY": api_key}
    response = client.post(
        reverse(view_name),
        data={},
        content_type="application/json",
        **headers,
    )

    assert response.status_code == 401


@pytest.mark.parametrize("view_name", WEBHOOK_VIEW_NAMES)
@pytest.mark.django_db
def test_talpa_webhook_accepts_valid_api_key(client, settings, view_name):
    response = client.post(
        reverse(view_name),
        data={},
        content_type="application/json",
        HTTP_WEBHOOK_API_KEY=settings.TALPA_WEBHOOK_API_KEY,
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_non_webhook_talpa_endpoint_does_not_require_webhook_api_key(client):
    response = client.get(reverse("parking_permits:product-list"))

    assert response.status_code == 200


class TalpaWebhookTestCase(APITestCase):
    def setUp(self):
        super().setUp()
        self.client.credentials(HTTP_WEBHOOK_API_KEY=settings.TALPA_WEBHOOK_API_KEY)


class PaymentViewTestCase(TalpaWebhookTestCase):
    talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
    url = reverse_lazy("parking_permits:payment-notify")

    def test_should_extend_permit_on_successful_payment(self):
        ext_request = ParkingPermitExtensionRequestFactory(
            order__talpa_order_id=self.talpa_order_id
        )
        data = {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}

        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)

        ext_request.refresh_from_db()
        self.assertTrue(ext_request.is_approved())

    def test_paid_extension_cannot_exceed_changed_primary_end(self):
        start = tz.now()
        primary = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            contract_type=ContractType.FIXED_PERIOD,
            start_time=start,
            end_time=start + relativedelta(months=1),
        )
        secondary = ParkingPermitFactory(
            customer=primary.customer,
            primary_vehicle=False,
            status=ParkingPermitStatus.VALID,
            contract_type=ContractType.FIXED_PERIOD,
            start_time=start,
            end_time=primary.end_time,
        )
        extension = ParkingPermitExtensionRequestFactory(
            permit=secondary,
            month_count=1,
            order__talpa_order_id=self.talpa_order_id,
            order__status=OrderStatus.DRAFT,
        )
        response = self.client.post(
            self.url,
            {
                "eventType": "PAYMENT_PAID",
                "orderId": self.talpa_order_id,
            },
        )
        self.assertEqual(response.status_code, 400)
        extension.refresh_from_db()
        secondary.refresh_from_db()
        extension.order.refresh_from_db()
        self.assertTrue(extension.is_cancelled())
        self.assertEqual(secondary.end_time, primary.end_time)
        self.assertEqual(extension.order.status, OrderStatus.DRAFT)
        self.assertIsNotNone(extension.order.paid_time)
        refund = Refund.objects.get(orders=extension.order)
        self.assertEqual(refund.status, RefundStatus.OPEN)
        self.assertIn(secondary, refund.permits.all())

    def test_paid_purchase_exceeding_primary_end_requires_refund(self):
        start = tz.now()
        primary = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            contract_type=ContractType.FIXED_PERIOD,
            start_time=start,
            end_time=start + relativedelta(months=1),
        )
        secondary = ParkingPermitFactory(
            customer=primary.customer,
            primary_vehicle=False,
            status=ParkingPermitStatus.PAYMENT_IN_PROGRESS,
            contract_type=ContractType.FIXED_PERIOD,
            start_time=start,
            month_count=2,
            end_time=start + relativedelta(months=2),
        )
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id, status=OrderStatus.DRAFT
        )
        order.permits.add(secondary)
        response = self.client.post(
            self.url,
            {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id},
        )
        self.assertEqual(response.status_code, 400)
        order.refresh_from_db()
        secondary.refresh_from_db()
        self.assertEqual(order.status, OrderStatus.DRAFT)
        self.assertEqual(secondary.status, ParkingPermitStatus.PAYMENT_IN_PROGRESS)
        refund = Refund.objects.get(orders=order)
        self.assertEqual(refund.status, RefundStatus.OPEN)

    def _create_paid_renewal_order(self, permit_status, subscription_status):
        end_time = tz.now() + relativedelta(days=2)
        permit = ParkingPermitFactory(
            status=permit_status,
            contract_type=ContractType.OPEN_ENDED,
            start_time=end_time - relativedelta(months=1),
            end_time=end_time,
        )
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id,
            customer=permit.customer,
            status=OrderStatus.DRAFT,
            type=OrderType.SUBSCRIPTION_RENEWED,
        )
        order.permits.add(permit)
        OrderItemFactory(
            order=order,
            permit=permit,
            product=ProductFactory(unit_price=Decimal(30)),
            subscription=SubscriptionFactory(status=subscription_status),
        )
        return order, permit

    def _assert_paid_renewal_rejected(self, order, permit):
        end_time = permit.end_time
        response = self.client.post(
            self.url, {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}
        )
        self.assertEqual(response.status_code, 400)
        order.refresh_from_db()
        permit.refresh_from_db()
        self.assertEqual(order.status, OrderStatus.DRAFT)
        self.assertIsNotNone(order.paid_time)
        self.assertIsNotNone(order.payment_processed_at)
        self.assertEqual(permit.end_time, end_time)
        refund = Refund.objects.get(orders=order)
        self.assertEqual(refund.status, RefundStatus.OPEN)
        self.assertIn(permit, refund.permits.all())
        return permit

    @patch("parking_permits.views.send_permit_email")
    def test_paid_renewal_for_closed_permit_requires_refund(self, mock_email):
        order, permit = self._create_paid_renewal_order(
            ParkingPermitStatus.CLOSED, SubscriptionStatus.CONFIRMED
        )
        permit = self._assert_paid_renewal_rejected(order, permit)
        self.assertEqual(permit.status, ParkingPermitStatus.CLOSED)
        mock_email.assert_not_called()

    @patch("parking_permits.views.send_permit_email")
    def test_paid_renewal_for_cancelled_subscription_requires_refund(self, mock_email):
        order, permit = self._create_paid_renewal_order(
            ParkingPermitStatus.VALID, SubscriptionStatus.CANCELLED
        )
        self._assert_paid_renewal_rejected(order, permit)
        mock_email.assert_not_called()

    def test_should_not_extend_permit_on_unsuccessful_payment(self):
        ext_request = ParkingPermitExtensionRequestFactory(
            order__talpa_order_id=self.talpa_order_id
        )
        data = {"eventType": "PAYMENT_NOT_PAID", "orderId": self.talpa_order_id}

        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 400)

        ext_request.refresh_from_db()
        self.assertTrue(ext_request.is_cancelled())

    def test_payment_view_should_return_bad_request_if_talpa_order_id_missing(self):
        data = {
            "eventType": "PAYMENT_PAID",
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 400)

    def test_payment_view_should_return_not_found_if_talpa_order_does_not_exist(
        self,
    ):
        data = {
            "eventType": "PAYMENT_PAID",
            "orderId": self.talpa_order_id,
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 404)

    @override_settings(DEBUG=True)
    def test_payment_view_should_update_order_and_permits_status(self):
        permit_1 = ParkingPermitFactory(status=ParkingPermitStatus.PAYMENT_IN_PROGRESS)
        permit_2 = ParkingPermitFactory(status=ParkingPermitStatus.PAYMENT_IN_PROGRESS)
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id, status=OrderStatus.DRAFT
        )
        order.permits.add(permit_1, permit_2)
        data = {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        permit_1.refresh_from_db()
        permit_2.refresh_from_db()
        self.assertEqual(order.status, OrderStatus.CONFIRMED)
        self.assertEqual(permit_1.status, ParkingPermitStatus.VALID)
        self.assertEqual(permit_2.status, ParkingPermitStatus.VALID)

    @override_settings(DEBUG=True)
    def test_payment_view_should_update_renewal_order_and_permit_status(self):
        permit_id = "80000001"
        permit_start_time = datetime.datetime(
            2023, 9, 12, 13, 46, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(
            2023, 10, 11, 23, 59, 0, tzinfo=datetime.UTC
        )
        permit = ParkingPermitFactory(
            id=permit_id,
            status=ParkingPermitStatus.PAYMENT_IN_PROGRESS,
            contract_type=ContractType.OPEN_ENDED,
            start_time=permit_start_time,
            end_time=permit_end_time,
            month_count=1,
        )
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id,
            status=OrderStatus.DRAFT,
            type=OrderType.SUBSCRIPTION_RENEWED,
        )
        order.permits.add(permit)
        data = {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        permit.refresh_from_db()
        self.assertEqual(order.status, OrderStatus.CONFIRMED)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        self.assertEqual(permit.start_time, permit_start_time)
        self.assertEqual(
            permit.end_time,
            datetime.datetime(2023, 11, 11, 21, 59, 59, 999999, tzinfo=datetime.UTC),
        )

    @patch("parking_permits.views.sync_with_parkkihubi")
    @patch("parking_permits.views.send_permit_email")
    def test_payment_view_should_renew_open_ended_permit_once_on_retry(
        self, mock_email, mock_sync
    ):
        start_time = tz.localtime().replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            contract_type=ContractType.OPEN_ENDED,
            start_time=start_time,
            end_time=get_end_time(start_time, 1),
            month_count=1,
        )
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id,
            status=OrderStatus.DRAFT,
            type=OrderType.SUBSCRIPTION_RENEWED,
        )
        order.permits.add(permit)
        data = {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}

        self.assertEqual(self.client.post(self.url, data).status_code, 200)
        self.assertEqual(self.client.post(self.url, data).status_code, 200)

        permit.refresh_from_db()
        self.assertEqual(permit.end_time, get_end_time(permit.start_time, 2))
        self.assertEqual(mock_email.call_count, 1)

    @override_settings(DEBUG=True)
    def test_payment_view_should_promote_next_vehicle_on_vehicle_changed_order(self):
        old_vehicle = VehicleFactory(registration_number="ABC-123")
        new_vehicle = VehicleFactory(registration_number="XYZ-789")
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.PAYMENT_IN_PROGRESS,
            contract_type=ContractType.OPEN_ENDED,
            vehicle=old_vehicle,
            next_vehicle=new_vehicle,
        )
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id,
            status=OrderStatus.DRAFT,
            type=OrderType.VEHICLE_CHANGED,
        )
        order.permits.add(permit)
        data = {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}
        with self.assertLogs("db", level="INFO") as logs:
            response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        permit.refresh_from_db()
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        self.assertEqual(permit.vehicle_id, new_vehicle.id)
        self.assertIsNone(permit.next_vehicle)
        log_output = "\n".join(logs.output)
        self.assertIn(f"vehicle_id={new_vehicle.id}", log_output)
        self.assertNotIn(new_vehicle.registration_number, log_output)
        self.assertNotIn(old_vehicle.registration_number, log_output)

    @override_settings(DEBUG=True)
    def test_payment_view_should_log_address_id_on_address_changed_order(self):
        old_address = AddressFactory(street_name="Vanhakatu", city="Helsinki")
        new_address = AddressFactory(street_name="Uusikatu", city="Helsinki")
        new_zone = ParkingZoneFactory()
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.PAYMENT_IN_PROGRESS,
            contract_type=ContractType.OPEN_ENDED,
            address=old_address,
            next_address=new_address,
            next_parking_zone=new_zone,
        )
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id,
            status=OrderStatus.DRAFT,
            type=OrderType.ADDRESS_CHANGED,
        )
        order.permits.add(permit)
        data = {"eventType": "PAYMENT_PAID", "orderId": self.talpa_order_id}
        with self.assertLogs("db", level="INFO") as logs:
            response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        permit.refresh_from_db()
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        self.assertEqual(permit.address_id, new_address.id)
        log_output = "\n".join(logs.output)
        self.assertIn(f"address_id={new_address.id}", log_output)
        self.assertNotIn(new_address.street_name, log_output)
        self.assertNotIn(old_address.street_name, log_output)


class BaseResolveEndpointTestCase(APITestCase):
    talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
    talpa_order_id = "d4745a07-de99-33f8-94d6-64595f7a8bc6"
    talpa_order_item_id = "2f20c06d-2a9a-4a60-be4b-504d8a2f8c02"
    talpa_product_id = "e490e13e-ecd1-4f4f-8e26-a29a5de42b80"
    user_id = "d86ca61d-97e9-410a-a1e3-4894873b1b46"
    permit_id = "80000001"

    def prepare_test_data(
        self,
        *,
        permit_id,
        unit_price,
        low_emission_discount,
        use_low_emission_vehicle=True,
        primary_permit=True,
    ):
        now = datetime.date.today()
        start_date = datetime.date(now.year, 1, 1)
        end_date = datetime.date(now.year, 12, 31)

        # NOTE: before the emission-field cleanup, this was a plain diesel-vehicle
        # which passed a factory-created LowEmissionCriteria, hence low-emission by default.
        # Noteworthily, some of the tests using this helper refer to normal-emission vehicles
        # despite using this default as these tests use an explicit low_emission_discount of zero.
        if use_low_emission_vehicle:
            vehicle_power_type = VehiclePowerTypeFactory(
                identifier="04", name="Electric"
            )
        else:
            vehicle_power_type = VehiclePowerTypeFactory(identifier="01", name="Bensin")
        vehicle = VehicleFactory(
            power_type=vehicle_power_type,
        )

        permit_start_time = datetime.datetime(
            now.year, 1, 20, 14, 26, 0, tzinfo=HELSINKI_TZ
        )
        permit_end_time = datetime.datetime(
            now.year, 2, 19, 23, 59, 0, tzinfo=HELSINKI_TZ
        )
        zone_a = ParkingZoneFactory(name="A")
        product_detail_list = [[(start_date, end_date), unit_price]]
        product = self.create_product_for_zone(
            zone_a, product_detail_list, low_emission_discount, self.talpa_product_id
        )
        permit = ParkingPermitFactory(
            id=permit_id,
            parking_zone=zone_a,
            vehicle=vehicle,
            contract_type=ContractType.OPEN_ENDED,
            start_time=permit_start_time,
            end_time=permit_end_time,
            month_count=1,
            primary_vehicle=primary_permit,
        )
        user = UserFactory(uuid=self.user_id)
        customer = CustomerFactory(user=user)
        order = OrderFactory(
            talpa_order_id=self.talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit)
        order.save()
        subscription = SubscriptionFactory(
            talpa_subscription_id=self.talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        OrderItemFactory(
            talpa_order_item_id=self.talpa_order_item_id,
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
        )
        return permit, product

    def prepare_request_data(
        self,
        permit,
        talpa_order_id,
        talpa_order_item_id,
        talpa_subscription_id,
        user_id,
    ):
        data = {
            "subscriptionId": talpa_subscription_id,
            "userId": user_id,
            "namespace": "asukaspysakointi",
            "orderItem": {
                "merchantId": "00243b8a-b30c-4370-af19-90631bf9a370",
                "orderItemId": talpa_order_item_id,
                "orderId": talpa_order_id,
                "meta": [
                    {
                        "orderItemMetaId": "ee04456f-b330-4dab-a277-12d5cd24a4b7",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "permitId",
                        "value": permit.id,
                        "label": None,
                        "visibleInCheckout": False,
                        "ordinal": None,
                    },
                ],
            },
        }
        return data

    def create_product_for_zone(
        self, zone, product_detail_list, low_emission_discount, talpa_product_id
    ):
        date_range, unit_price = product_detail_list[0]
        start_date, end_date = date_range
        return ProductFactory(
            zone=zone,
            type=ProductType.RESIDENT,
            start_date=start_date,
            end_date=end_date,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
            talpa_product_id=talpa_product_id,
        )


class ResolvePriceViewTestCase(BaseResolveEndpointTestCase):
    def test_resolve_price_view_should_return_bad_request_if_subscription_id_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-price")
        data = {
            "orderId": self.talpa_order_id,
            "userId": self.user_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_resolve_price_view_should_return_bad_request_if_user_id_missing(self):
        url = reverse("parking_permits:talpa-price")
        data = {
            "subscription_id": self.talpa_subscription_id,
            "orderId": self.talpa_order_id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_resolve_price_view_should_return_bad_request_if_order_meta_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-price")
        data = {
            "permitId": self.permit_id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_resolve_price_view_should_return_bad_request_if_permit_id_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-price")
        data = {
            "orderId": self.talpa_order_id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_resolve_price_view_for_normal_emission_vehicle(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
            use_low_emission_vehicle=False,
        )
        url = reverse("parking_permits:talpa-price")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("priceNet"), "47.81")
        self.assertEqual(response.data.get("priceVat"), "12.19")
        self.assertEqual(response.data.get("priceGross"), "60.00")

    def test_resolve_price_view_for_low_emission_vehicle(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0.25)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
        )
        url = reverse("parking_permits:talpa-price")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("priceGross"), "45.00")
        self.assertEqual(response.data.get("priceVat"), "9.14")
        self.assertEqual(response.data.get("priceNet"), "35.86")

    def test_resolve_price_view_for_secondary_normal_emission_vehicle(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
            primary_permit=False,
            use_low_emission_vehicle=False,
        )
        url = reverse("parking_permits:talpa-price")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("priceGross"), "90.00")
        self.assertEqual(response.data.get("priceVat"), "18.29")
        self.assertEqual(response.data.get("priceNet"), "71.71")

    def test_resolve_price_view_for_secondary_low_emission_vehicle(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0.25)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
            primary_permit=False,
        )
        url = reverse("parking_permits:talpa-price")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("priceGross"), "67.50")
        self.assertEqual(response.data.get("priceVat"), "13.72")
        self.assertEqual(response.data.get("priceNet"), "53.78")

    def test_resolve_price_view_should_return_error_if_permit_products_missing(
        self,
    ):
        permit = ParkingPermitFactory(
            id=self.permit_id,
            contract_type=ContractType.OPEN_ENDED,
            month_count=1,
        )
        url = reverse("parking_permits:talpa-price")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertNotEqual(response.data.get("errorMessage"), "")

    @freeze_time(tz.make_aware(datetime.datetime(2025, 2, 24, 0, 22)))
    def test_resolve_price_view_should_return_correct_product_if_price_changes(
        self,
    ):
        # Original product
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0.25)
        start_date = datetime.date(2024, 1, 1)
        end_date = datetime.date(2024, 11, 30)

        zone_d = ParkingZoneFactory(name="D")
        product_detail_list = [[(start_date, end_date), unit_price]]
        self.create_product_for_zone(
            zone_d, product_detail_list, low_emission_discount, self.talpa_product_id
        )

        # Price change for the product 1.12.
        unit_price = Decimal(64.50)
        low_emission_discount = Decimal(0.25)
        start_date = datetime.date(2024, 12, 1)
        end_date = datetime.date(2025, 12, 31)

        product_detail_list = [[(start_date, end_date), unit_price]]
        self.create_product_for_zone(
            zone_d,
            product_detail_list,
            low_emission_discount,
            "e490e13e-ecd1-4f4f-8e26-a29a5de42b81",
        )

        # Permit
        permit_start_time = datetime.datetime(
            2024, 1, 20, 14, 26, 0, tzinfo=HELSINKI_TZ
        )
        permit_end_time = datetime.datetime(2025, 2, 19, 23, 59, 0, tzinfo=HELSINKI_TZ)

        permit = ParkingPermitFactory(
            id=self.permit_id,
            parking_zone=zone_d,
            # vehicle=vehicle,
            contract_type=ContractType.OPEN_ENDED,
            start_time=permit_start_time,
            end_time=permit_end_time,
            month_count=1,
            primary_vehicle=True,
        )

        url = reverse("parking_permits:talpa-price")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.get("priceGross"), "64.50")


class ResolveProductViewTestCase(BaseResolveEndpointTestCase):
    def test_resolve_product_view_should_return_bad_request_if_subscription_id_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-product")
        data = {
            "orderId": self.talpa_order_id,
            "userId": self.user_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_resolve_product_view_should_return_bad_request_if_user_id_missing(self):
        url = reverse("parking_permits:talpa-product")
        data = {
            "subscription_id": self.talpa_subscription_id,
            "orderId": self.talpa_order_id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_resolve_product_view_should_return_bad_request_if_order_meta_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-product")
        data = {
            "permitId": self.permit_id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_resolve_product_view_should_return_bad_request_if_permit_id_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-product")
        data = {
            "orderId": self.talpa_order_id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_resolve_product_view_for_permit(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
        )
        url = reverse("parking_permits:talpa-product")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("productId"), str(product.talpa_product_id))
        self.assertEqual(response.data.get("productName"), product.name)
        self.assertEqual(response.data.get("productLabel"), permit.vehicle.description)
        order_item_metas = response.data.get("orderItemMetas")
        permit_end_time = get_meta_value(order_item_metas, "endDate")
        fixed_end_time = tz.localtime(
            permit.end_time + relativedelta(months=1)
        ).strftime(TIME_FORMAT)
        self.assertEqual(permit_end_time, fixed_end_time)
        permit_id_meta = get_meta_item(order_item_metas, "permitId")
        self.assertEqual(permit_id_meta.get("visibleInCheckout"), False)

    def test_resolve_product_view_after_vehicle_change(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
        )
        url = reverse("parking_permits:talpa-product")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("productId"), str(product.talpa_product_id))
        self.assertEqual(response.data.get("productName"), product.name)
        self.assertEqual(response.data.get("productLabel"), permit.vehicle.description)

        # Change vehicle
        vehicle = VehicleFactory(registration_number="DON-313")
        permit.vehicle = vehicle
        permit.save()

        # Check that vehicle change is reflected in product
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("productId"), str(product.talpa_product_id))
        self.assertEqual(response.data.get("productName"), product.name)
        self.assertEqual(response.data.get("productLabel"), permit.vehicle.description)
        order_item_metas = response.data.get("orderItemMetas")
        permit_end_time = get_meta_value(order_item_metas, "endDate")
        fixed_end_time = tz.localtime(
            permit.end_time + relativedelta(months=1)
        ).strftime(TIME_FORMAT)
        self.assertEqual(permit_end_time, fixed_end_time)

    def test_resolve_product_view_after_address_change(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
        )
        url = reverse("parking_permits:talpa-product")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("productId"), str(product.talpa_product_id))
        self.assertEqual(response.data.get("productName"), product.name)
        self.assertEqual(response.data.get("productLabel"), permit.vehicle.description)

        # Change address to another zone
        talpa_product_id_zone_b = "3d2a87a1-f245-4cd8-9f67-d1b6b50a48bb"
        zone_b = ParkingZoneFactory(name="B")
        product_detail_list = [
            [(permit.start_time.date(), permit.end_time.date()), unit_price]
        ]
        product_b = self.create_product_for_zone(
            zone_b, product_detail_list, low_emission_discount, talpa_product_id_zone_b
        )
        permit.parking_zone = zone_b
        permit.save()

        # Check that address zone change is reflected in product
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(
            response.data.get("productId"), str(product_b.talpa_product_id)
        )
        self.assertEqual(response.data.get("productName"), product_b.name)
        self.assertEqual(response.data.get("productLabel"), permit.vehicle.description)
        order_item_metas = response.data.get("orderItemMetas")
        permit_end_time = get_meta_value(order_item_metas, "endDate")
        fixed_end_time = tz.localtime(
            permit.end_time + relativedelta(months=1)
        ).strftime(TIME_FORMAT)
        self.assertEqual(permit_end_time, fixed_end_time)

    def test_resolve_product_view_after_primary_permit_ending(self):
        unit_price = Decimal(60)
        low_emission_discount = Decimal(0)
        permit, product = self.prepare_test_data(
            permit_id=self.permit_id,
            unit_price=unit_price,
            low_emission_discount=low_emission_discount,
            primary_permit=False,
        )
        url = reverse("parking_permits:talpa-product")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertEqual(response.data.get("productId"), str(product.talpa_product_id))
        self.assertEqual(response.data.get("productName"), product.name)
        self.assertEqual(response.data.get("productLabel"), permit.vehicle.description)
        order_item_metas = response.data.get("orderItemMetas")
        permit_end_time = get_meta_value(order_item_metas, "endDate")
        fixed_end_time = tz.localtime(
            permit.end_time + relativedelta(months=1)
        ).strftime(TIME_FORMAT)
        self.assertEqual(permit_end_time, fixed_end_time)

        permit.refresh_from_db()
        # Check that permit has been marked as primary
        self.assertEqual(permit.primary_vehicle, True)

    def test_resolve_product_view_should_return_error_if_permit_products_missing(
        self,
    ):
        permit = ParkingPermitFactory(
            id=self.permit_id,
            contract_type=ContractType.OPEN_ENDED,
            month_count=1,
        )
        url = reverse("parking_permits:talpa-product")
        data = self.prepare_request_data(
            permit,
            self.talpa_order_id,
            self.talpa_order_item_id,
            self.talpa_subscription_id,
            self.user_id,
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data.get("subscriptionId"), self.talpa_subscription_id
        )
        self.assertEqual(response.data.get("userId"), self.user_id)
        self.assertNotEqual(response.data.get("errorMessage"), "")


class ResolveRightOfPurchaseViewTestCase(APITestCase):
    def test_right_of_purchase_view_should_return_bad_request_if_talpa_order_id_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-right-of-purchase")
        data = {
            "permitId": "80000001",
            "userId": "d86ca61d-97e9-410a-a1e3-4894873b1b46",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_right_of_purchase_view_should_return_bad_request_if_permit_id_missing(
        self,
    ):
        url = reverse("parking_permits:talpa-right-of-purchase")
        data = {
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
            "userId": "d86ca61d-97e9-410a-a1e3-4894873b1b46",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_right_of_purchase_view_should_return_bad_request_if_user_id_missing(self):
        url = reverse("parking_permits:talpa-right-of-purchase")
        data = {
            "permitId": "80000001",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_right_of_purchase_view_permit_not_found(self):
        talpa_order_id = "d4745a07-de99-33f8-94d6-64595f7a8bc6"
        talpa_order_item_id = "2f20c06d-2a9a-4a60-be4b-504d8a2f8c02"
        user_id = "d86ca61d-97e9-410a-a1e3-4894873b1b46"
        permit_id = "80000001"
        url = reverse("parking_permits:talpa-right-of-purchase")
        data = {
            "orderId": talpa_order_id,
            "namespace": "asukaspysakointi",
            "userId": user_id,
            "orderItem": {
                "merchantId": "00243b8a-b30c-4370-af19-90631bf9a370",
                "orderItemId": talpa_order_item_id,
                "orderId": talpa_order_id,
                "meta": [
                    {
                        "orderItemMetaId": "ee04456f-b330-4dab-a277-12d5cd24a4b7",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "permitId",
                        "value": permit_id,
                        "label": None,
                        "visibleInCheckout": False,
                        "ordinal": None,
                    },
                ],
            },
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.get("rightOfPurchase"), False)
        self.assertEqual(response.data.get("userId"), user_id)
        self.assertEqual(
            response.data.get("errorMessage"),
            "ParkingPermit matching query does not exist.",
        )

    @pytest.mark.skip(
        reason="Temporary skip Traficom checks until vehicle user data is quaranteed to be available always"
    )
    @override_settings(
        DEBUG=True,
        TRAFICOM_CHECK=False,
    )
    @patch.object(Customer, "fetch_vehicle_detail")
    @patch.object(Customer, "fetch_driving_licence_detail")
    def test_right_of_purchase_view_when_vehicle_is_decommissioned(
        self, mock_fetch_driving_licence_detail, mock_fetch_vehicle_detail
    ):
        talpa_order_id = "d4745a07-de99-33f8-94d6-64595f7a8bc6"
        talpa_order_item_id = "2f20c06d-2a9a-4a60-be4b-504d8a2f8c02"
        user = UserFactory(uuid="a571a903-b0d2-4b36-80ff-348173e6d085")
        customer = CustomerFactory(user=user)
        permit = ParkingPermitFactory(
            id="80000163",
            status=ParkingPermitStatus.VALID,
            customer=customer,
        )
        vehicle = VehicleFactory()
        vehicle.users.add(
            VehicleUser.objects.create(national_id_number=customer.national_id_number)
        )

        vehicle_error_msg = f"Vehicle {vehicle.registration_number} is decommissioned"
        mock_fetch_driving_licence_detail.return_value = None
        mock_fetch_vehicle_detail.side_effect = TraficomFetchVehicleError(
            vehicle_error_msg
        )

        url = reverse("parking_permits:talpa-right-of-purchase")
        data = {
            "orderId": talpa_order_id,
            "namespace": "asukaspysakointi",
            "userId": str(user.uuid),
            "orderItem": {
                "merchantId": "00243b8a-b30c-4370-af19-90631bf9a370",
                "orderItemId": talpa_order_item_id,
                "orderId": talpa_order_id,
                "meta": [
                    {
                        "orderItemMetaId": "ee04456f-b330-4dab-a277-12d5cd24a4b7",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "permitId",
                        "value": permit.id,
                        "label": None,
                        "visibleInCheckout": False,
                        "ordinal": None,
                    },
                ],
            },
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.get("rightOfPurchase"), False)
        self.assertEqual(response.data.get("userId"), str(user.uuid))
        self.assertEqual(
            response.data.get("errorMessage"),
            vehicle_error_msg,
        )

    def get_person_info(self, customer):
        primary_address_data = to_dict(customer.primary_address)
        if primary_address_data:
            primary_address_data.update(
                {
                    "apartment": customer.primary_address_apartment,
                    "apartment_sv": customer.primary_address_apartment_sv,
                }
            )
        other_address_data = to_dict(customer.other_address)
        if other_address_data:
            other_address_data.update(
                {
                    "apartment": customer.other_address_apartment,
                    "apartment_sv": customer.other_address_apartment_sv,
                }
            )
        return {
            "national_id_number": customer.national_id_number,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "primary_address": primary_address_data,
            "other_address": other_address_data,
            "phone_number": "",
            "email": "",
            "address_security_ban": False,
            "driver_license_checked": False,
        }

    @override_settings(
        DEBUG=True,
        TRAFICOM_CHECK=False,
    )
    @patch("parking_permits.services.dvv.get_person_info")
    @patch.object(Customer, "fetch_vehicle_detail")
    @patch.object(Customer, "fetch_driving_licence_detail")
    def test_right_of_purchase_view_is_valid(
        self,
        mock_fetch_driving_licence_detail,
        mock_fetch_vehicle_detail,
        mock_get_person_info,
    ):
        talpa_order_id = "d4745a07-de99-33f8-94d6-64595f7a8bc6"
        talpa_order_item_id = "2f20c06d-2a9a-4a60-be4b-504d8a2f8c02"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        address = AddressFactory(
            street_name="Mannerheimintie",
            street_number="2",
            street_name_sv="Mannerheimvägen",
            city="HELSINKI",
            city_sv="HELSINGFORS",
            postal_code="00100",
        )
        user = UserFactory(uuid="a571a903-b0d2-4b36-80ff-348173e6d085")
        customer = CustomerFactory(
            user=user,
            primary_address=address,
            primary_address_apartment="A 1 D6",
            other_address=None,
        )
        mock_get_person_info.return_value = self.get_person_info(customer)
        permit_start_time = datetime.datetime(
            2023, 9, 12, 13, 46, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(
            2023, 10, 11, 23, 59, 0, tzinfo=datetime.UTC
        )
        permit = ParkingPermitFactory(
            id="80000163",
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
            address=address,
            address_apartment="A 1 D6",
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2023-09-12T13:46:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )
        order.permits.add(permit)
        order.save()
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        unit_price = Decimal(30)
        product = ProductFactory(
            talpa_product_id="68db99cb-2ae5-36fd-bc18-51d30f1116bd",
            unit_price=unit_price,
        )
        OrderItemFactory(
            talpa_order_item_id=talpa_order_item_id,
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
        )

        vehicle = VehicleFactory(registration_number="ABC-123")
        vehicle.users.add(
            VehicleUser.objects.create(national_id_number=customer.national_id_number)
        )
        DrivingLicence.objects.create(
            customer=customer,
            start_date=datetime.datetime.strptime("2023-01-01", "%Y-%m-%d").date(),
            active=True,
        )

        mock_fetch_driving_licence_detail.return_value = None
        mock_fetch_vehicle_detail.return_value = vehicle

        url = reverse("parking_permits:talpa-right-of-purchase")
        data = {
            "orderId": talpa_order_id,
            "namespace": "asukaspysakointi",
            "userId": str(user.uuid),
            "orderItem": {
                "merchantId": "00243b8a-b30c-4370-af19-90631bf9a370",
                "orderItemId": talpa_order_item_id,
                "orderId": talpa_order_id,
                "productId": product.talpa_product_id,
                "productName": "Pysäköintialue K",
                "productLabel": "Ajoneuvo: FLN-835 Mercedes-Benz Vito Tourer Yksikerroksinen (CI) 3ov 1950cm3 A",
                "productDescription": "12.09.2023 - 11.10.2023",
                "unit": "kk",
                "quantity": 1,
                "rowPriceNet": "35.86",
                "rowPriceVat": "9.14",
                "rowPriceTotal": "45.00",
                "vatPercentage": "25.50",
                "priceNet": "35.86",
                "priceVat": "9.14",
                "priceGross": "45.00",
                "originalPriceNet": None,
                "originalPriceVat": None,
                "originalPriceGross": None,
                "periodFrequency": 1,
                "periodUnit": "weekly",
                "periodCount": None,
                "startDate": "2023-09-12T13:46:00",
                "billingStartDate": None,
                "invoicingDate": None,
                "invoicingStatus": None,
                "meta": [
                    {
                        "orderItemMetaId": "9a672f56-2bad-4510-9831-3c4dad12928f",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "permitType",
                        "value": "Määräaikainen 1 kk",
                        "label": "Pysäköintitunnuksen kesto",
                        "visibleInCheckout": True,
                        "ordinal": "1",
                    },
                    {
                        "orderItemMetaId": "d1d4ba0a-dc0e-41ac-b52a-1845de02dcee",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "endDate",
                        "value": "11.10.2023 23:59",
                        "label": "Pysäköintitunnuksen päättymispäivä",
                        "visibleInCheckout": True,
                        "ordinal": "3",
                    },
                    {
                        "orderItemMetaId": "22f4bad6-3410-479e-8acb-acd890f6013b",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "startDate",
                        "value": "11.09.2023",
                        "label": "Pysäköintitunnuksen alkamispäivä*",
                        "visibleInCheckout": True,
                        "ordinal": "2",
                    },
                    {
                        "orderItemMetaId": "30579a8c-51af-42d1-bce4-a8afdc381a6e",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "terms",
                        "value": "* Tunnus on voimassa valitsemastasi alkamispäivästä lähtien, "
                        + "kun maksusuoritus on hyväksytty.",
                        "label": "",
                        "visibleInCheckout": True,
                        "ordinal": "4",
                    },
                    {
                        "orderItemMetaId": "c4caf437-d4ee-43e6-b547-f32e89929773",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "sourceOrderItemId",
                        "value": "243",
                        "label": None,
                        "visibleInCheckout": False,
                        "ordinal": "0",
                    },
                    {
                        "orderItemMetaId": "ee04456f-b330-4dab-a277-12d5cd24a4b7",
                        "orderItemId": talpa_order_item_id,
                        "orderId": talpa_order_id,
                        "key": "permitId",
                        "value": permit.id,
                        "label": None,
                        "visibleInCheckout": False,
                        "ordinal": None,
                    },
                ],
            },
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.get("rightOfPurchase"), True)
        self.assertEqual(response.data.get("userId"), str(user.uuid))


class OrderViewTestCase(TalpaWebhookTestCase):
    def test_order_view_should_return_bad_request_if_talpa_order_id_missing(self):
        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
            "subscriptionId": "f769b803-0bd0-489d-aa81-b35af391f391",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_order_view_should_return_bad_request_if_talpa_subscription_id_missing(
        self,
    ):
        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_order_view_should_return_bad_request_if_subbing_fixed_period_permit(self):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"

        permit = ParkingPermitFactory(contract_type=ContractType.FIXED_PERIOD)
        subscription = SubscriptionFactory(talpa_subscription_id=talpa_subscription_id)
        OrderItemFactory(
            subscription=subscription,
            permit=permit,
        )

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
            "orderId": talpa_order_id,
            "subscriptionId": talpa_subscription_id,
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)
        response_message = json.loads(response.content.decode("utf-8"))["message"]
        self.assertEqual(
            response_message, "Permit contract type differs from open ended."
        )

    def test_order_view_should_return_not_found_if_talpa_subscription_does_not_exist(
        self,
    ):
        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
            "subscriptionId": "f769b803-0bd0-489d-aa81-b35af391f391",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 404)

    def test_order_cancellation_of_permit_extension(self):
        talpa_existing_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        customer = CustomerFactory()
        order = OrderFactory(
            talpa_order_id=talpa_existing_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2024-02-08T10:00:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )

        ext_request = ParkingPermitExtensionRequestFactory(
            permit__customer=customer, order=order
        )

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "ORDER_CANCELLED",
            "orderId": talpa_existing_order_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        # Order and permit statuses should change to cancelled
        self.assertEqual(order.status, OrderStatus.CANCELLED)

        ext_request.refresh_from_db()
        self.assertTrue(ext_request.is_cancelled())

    def test_order_cancellation(self):
        talpa_existing_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2024, 2, 8, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2024, 3, 7, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
            end_type=ParkingPermitEndType.IMMEDIATELY,
        )
        order = OrderFactory(
            talpa_order_id=talpa_existing_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2024-02-08T10:00:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )
        order.permits.add(permit)
        order.save()

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "ORDER_CANCELLED",
            "orderId": talpa_existing_order_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        permit.refresh_from_db()
        # Order and permit statuses should change to cancelled
        self.assertEqual(order.status, OrderStatus.CANCELLED)
        self.assertEqual(permit.status, ParkingPermitStatus.CANCELLED)

    def test_order_cancellation_permit_ending_after_current_period(self):
        talpa_existing_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2024, 2, 8, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2024, 3, 7, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
            end_type=ParkingPermitEndType.AFTER_CURRENT_PERIOD,
        )
        order = OrderFactory(
            talpa_order_id=talpa_existing_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2024-02-08T10:00:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )
        order.permits.add(permit)
        order.save()

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "ORDER_CANCELLED",
            "orderId": talpa_existing_order_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        permit.refresh_from_db()
        # Order and permit statuses should not change
        self.assertEqual(order.status, OrderStatus.CONFIRMED)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)

    def test_order_cancellation_permit_ending_previous_day_end(self):
        talpa_existing_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2024, 2, 8, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2024, 3, 7, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
            end_type=ParkingPermitEndType.PREVIOUS_DAY_END,
        )
        order = OrderFactory(
            talpa_order_id=talpa_existing_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2024-02-08T10:00:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )
        order.permits.add(permit)
        order.save()

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "ORDER_CANCELLED",
            "orderId": talpa_existing_order_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        permit.refresh_from_db()
        # Order and permit statuses should not change
        self.assertEqual(order.status, OrderStatus.CONFIRMED)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)

    def test_order_cancellation_for_closed_permit(self):
        talpa_existing_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2024, 2, 8, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2024, 3, 7, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.CLOSED,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
        )
        order = OrderFactory(
            talpa_order_id=talpa_existing_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2024-02-08T10:00:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )
        order.permits.add(permit)
        order.save()

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "ORDER_CANCELLED",
            "orderId": talpa_existing_order_id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        permit.refresh_from_db()
        # Order and permit statuses should not change
        self.assertEqual(order.status, OrderStatus.CONFIRMED)
        self.assertEqual(permit.status, ParkingPermitStatus.CLOSED)

    @override_settings(DEBUG=True)
    @patch.object(OrderValidator, "validate_order")
    def test_subscription_renewal(self, mock_validate_order):
        talpa_existing_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_existing_order_item_id = "7c779368-7e5f-42dc-9ffe-554915cb5540"
        talpa_new_order_id = "c6f70a98-23d1-46f0-b9cd-c01c6f78e075"
        talpa_new_order_item_id = "5720b2dd-7226-498f-84c8-2ddb1fa1bada"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2023, 4, 30, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2023, 5, 29, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
        )
        order = OrderFactory(
            talpa_order_id=talpa_existing_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2023-06-01T15:46:05.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
        )
        order.permits.add(permit)
        order.save()
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        unit_price = Decimal(30)
        product = ProductFactory(unit_price=unit_price)
        OrderItemFactory(
            talpa_order_item_id=talpa_existing_order_item_id,
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
        )

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_new_order_id,
        }

        mock_validate_order.return_value = get_validated_order_data(
            talpa_new_order_id, talpa_new_order_item_id
        )

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription.refresh_from_db()
        subscription_order = subscription.order_items.first().order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(
            str(subscription_order.talpa_order_id), talpa_existing_order_id
        )
        self.assertEqual(subscription.status, SubscriptionStatus.CONFIRMED)
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        order = Order.objects.get(talpa_order_id=talpa_new_order_id)
        permit.refresh_from_db()
        self.assertEqual(str(order.talpa_order_id), talpa_new_order_id)
        self.assertEqual(order.customer, permit.customer)
        self.assertEqual(order.status, OrderStatus.DRAFT)
        self.assertEqual(order.type, OrderType.SUBSCRIPTION_RENEWED)
        self.assertEqual(order.payment_type, OrderPaymentType.ONLINE_PAYMENT)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        self.assertEqual(
            permit.end_time,
            datetime.datetime(2023, 5, 29, 23, 59, 0, tzinfo=datetime.UTC),
        )
        order_item = order.order_items.first()
        self.assertAlmostEqual(order_item.vat, Decimal(0.255), delta=Decimal("0.01"))
        self.assertEqual(order_item.vat_percentage, 25.5)

    @override_settings(DEBUG=True)
    def test_subscription_renewal_already_renewed(self):
        talpa_order_id = "c6f70a98-23d1-46f0-b9cd-c01c6f78e075"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2023, 4, 30, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2023, 5, 29, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
            paid_time=tz.make_aware(
                datetime.datetime.strptime(
                    "2023-06-01T15:46:05.000Z", "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            ),
            type=OrderType.SUBSCRIPTION_RENEWED,
            payment_type=OrderPaymentType.ONLINE_PAYMENT,
        )
        order.permits.add(permit)
        order.save()
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        unit_price = Decimal(30)
        product = ProductFactory(unit_price=unit_price)
        OrderItemFactory(
            talpa_order_item_id=talpa_order_id,
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
        )

        url = reverse("parking_permits:order-notify")
        data = {
            "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription.refresh_from_db()
        subscription_order = subscription.order_items.first().order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(str(subscription_order.talpa_order_id), talpa_order_id)
        self.assertEqual(subscription.status, SubscriptionStatus.CONFIRMED)
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        order = Order.objects.get(talpa_order_id=talpa_order_id)
        permit.refresh_from_db()
        self.assertEqual(str(order.talpa_order_id), talpa_order_id)
        self.assertEqual(order.customer, permit.customer)
        self.assertEqual(order.status, OrderStatus.CONFIRMED)
        self.assertEqual(order.type, OrderType.SUBSCRIPTION_RENEWED)
        self.assertEqual(order.payment_type, OrderPaymentType.ONLINE_PAYMENT)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        self.assertEqual(
            permit.end_time,
            datetime.datetime(2023, 5, 29, 23, 59, 0, tzinfo=datetime.UTC),
        )

    @patch.object(OrderValidator, "validate_order")
    def _assert_renewal_rejected(
        self, permit_status, subscription_status, mock_validate_order
    ):
        talpa_new_order_id = "c6f70a98-23d1-46f0-b9cd-c01c6f78e075"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        permit = ParkingPermitFactory(
            status=permit_status, contract_type=ContractType.OPEN_ENDED
        )
        order = OrderFactory(
            talpa_order_id="d86ca61d-97e9-410a-a1e3-4894873b1b35",
            customer=permit.customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit)
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=subscription_status,
        )
        OrderItemFactory(order=order, permit=permit, subscription=subscription)

        response = self.client.post(
            reverse("parking_permits:order-notify"),
            {
                "eventType": "SUBSCRIPTION_RENEWAL_ORDER_CREATED",
                "subscriptionId": talpa_subscription_id,
                "orderId": talpa_new_order_id,
            },
        )

        self.assertEqual(response.status_code, 400)
        mock_validate_order.assert_not_called()
        self.assertFalse(
            Order.objects.filter(talpa_order_id=talpa_new_order_id).exists()
        )

    def test_subscription_renewal_rejected_for_cancelled_subscription(self):
        self._assert_renewal_rejected(
            ParkingPermitStatus.VALID, SubscriptionStatus.CANCELLED
        )

    def test_subscription_renewal_rejected_for_closed_permit(self):
        self._assert_renewal_rejected(
            ParkingPermitStatus.CLOSED, SubscriptionStatus.CONFIRMED
        )


class SubscriptionViewTestCase(TalpaWebhookTestCase):
    def test_subscription_view_should_return_bad_request_if_talpa_order_id_missing(
        self,
    ):
        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CREATED",
            "subscriptionId": "f769b803-0bd0-489d-aa81-b35af391f391",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_subscription_view_should_return_not_found_if_talpa_order_does_not_exist(
        self,
    ):
        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CREATED",
            "subscriptionId": "f769b803-0bd0-489d-aa81-b35af391f391",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
            "orderItemId": "819daecd-5ebb-4a94-924e-9710069e9285",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 404)

    def test_subscription_view_should_return_not_found_if_talpa_subscription_does_not_exist(
        self,
    ):
        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CANCELLED",
            "subscriptionId": "f769b803-0bd0-489d-aa81-b35af391f391",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
            "orderItemId": "819daecd-5ebb-4a94-924e-9710069e9285",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 404)

    def test_subscription_view_should_return_bad_request_if_talpa_order_item_id_missing(
        self,
    ):
        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CREATED",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b36",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_subscription_view_should_return_bad_request_if_talpa_subscription_id_missing(
        self,
    ):
        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CREATED",
            "orderId": "d86ca61d-97e9-410a-a1e3-4894873b1b35",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    @patch.object(SubscriptionValidator, "validate_subscription")
    @patch.object(OrderValidator, "validate_order")
    def test_subscription_view_should_return_bad_request_if_subbing_fixed_period_permit(
        self,
        mock_validate_order,
        mock_validate_subscription,
    ):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_order_item_id = "819daecd-5ebb-4a94-924e-9710069e9285"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"

        customer = CustomerFactory()
        permit = ParkingPermitFactory(
            contract_type=ContractType.FIXED_PERIOD,
            customer=customer,
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        OrderItemFactory(
            order=order,
            permit=permit,
        )

        mock_validate_order.return_value = get_validated_order_data(
            talpa_order_id, order.order_items.first().talpa_order_item_id
        )
        mock_validate_subscription.return_value = get_validated_subscription_data(
            talpa_subscription_id, talpa_order_id, talpa_order_item_id, permit.id
        )

        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CREATED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
            "orderItemId": talpa_order_item_id,
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 400)
        response_message = json.loads(response.content.decode("utf-8"))["message"]
        self.assertEqual(
            response_message, "Permit contract type differs from open ended."
        )

    @override_settings(DEBUG=True)
    @patch.object(SubscriptionValidator, "validate_subscription")
    @patch.object(OrderValidator, "validate_order")
    def test_subscription_creation(
        self, mock_validate_order, mock_validate_subscription
    ):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_order_item_id = "819daecd-5ebb-4a94-924e-9710069e9285"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        permit_1 = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID, customer=customer
        )
        permit_2 = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID, customer=customer
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit_1, permit_2)
        order.save()
        unit_price = Decimal(30)
        product = ProductFactory(unit_price=unit_price)
        OrderItemFactory(
            order=order,
            product=product,
            permit=permit_1,
        )
        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CREATED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
            "orderItemId": talpa_order_item_id,
        }

        mock_validate_order.return_value = get_validated_order_data(
            talpa_order_id, order.order_items.first().talpa_order_item_id
        )

        mock_validate_subscription.return_value = get_validated_subscription_data(
            talpa_subscription_id, talpa_order_id, talpa_order_item_id, permit_1.id
        )

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription = Subscription.objects.get(
            talpa_subscription_id=talpa_subscription_id
        )
        subscription_order_item = subscription.order_items.first()
        subscription_order = subscription_order_item.order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(
            str(subscription_order_item.talpa_order_item_id), talpa_order_item_id
        )
        self.assertEqual(str(subscription_order.talpa_order_id), talpa_order_id)
        self.assertEqual(subscription.status, SubscriptionStatus.CONFIRMED)
        order.refresh_from_db()
        self.assertEqual(subscription_order, order)
        self.assertEqual(subscription_order.status, OrderStatus.CONFIRMED)
        self.assertEqual(permit_1.status, ParkingPermitStatus.VALID)
        self.assertEqual(permit_2.status, ParkingPermitStatus.VALID)

    @override_settings(DEBUG=True)
    @patch.object(OrderValidator, "validate_order")
    @freeze_time("2023-05-30")
    def test_subscription_cancellation(self, mock_validate_order):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_order_item_id = "819daecd-5ebb-4a94-924e-9710069e9285"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2023, 5, 29, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2023, 6, 28, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit)
        order.save()
        unit_price = Decimal(60)
        product = ProductFactory(unit_price=unit_price)
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        OrderItemFactory(
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
        )

        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CANCELLED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
            "orderItemId": talpa_order_item_id,
        }

        mock_validate_order.return_value = get_validated_order_data(
            talpa_order_id, order.order_items.first().talpa_order_item_id
        )

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription.refresh_from_db()
        subscription_order = subscription.order_items.first().order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(str(subscription_order.talpa_order_id), talpa_order_id)
        self.assertEqual(subscription.status, SubscriptionStatus.CANCELLED)
        order.refresh_from_db()
        self.assertEqual(subscription_order, order)
        self.assertEqual(subscription_order.status, OrderStatus.CANCELLED)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)

    @override_settings(DEBUG=True)
    @patch.object(OrderValidator, "validate_order")
    @freeze_time("2024-05-30")
    def test_subscription_cancellation_with_refund(self, mock_validate_order):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_order_item_id = "819daecd-5ebb-4a94-924e-9710069e9285"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        high_emission_vehicle = VehicleFactory(
            power_type=VehiclePowerTypeFactory(identifier="01", name="Bensin"),
        )
        permit_start_time = datetime.datetime(
            2024, 3, 16, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2024, 7, 15, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
            vehicle=high_emission_vehicle,
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit)
        order.save()
        unit_price = Decimal(60)
        product = ProductFactory(unit_price=unit_price)
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        OrderItemFactory(
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
            quantity=1,
            unit_price=unit_price,
            payment_unit_price=unit_price,
        )

        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CANCELLED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
            "orderItemId": talpa_order_item_id,
        }

        mock_validate_order.return_value = get_validated_order_data(
            talpa_order_id, order.order_items.first().talpa_order_item_id
        )

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription.refresh_from_db()
        subscription_order = subscription.order_items.first().order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(str(subscription_order.talpa_order_id), talpa_order_id)
        self.assertEqual(subscription.status, SubscriptionStatus.CANCELLED)
        order.refresh_from_db()
        self.assertEqual(subscription_order, order)
        self.assertEqual(subscription_order.status, OrderStatus.CANCELLED)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        refund = Refund.objects.filter(orders=order).first()
        self.assertEqual(refund.orders.first(), order)
        self.assertEqual(refund.amount, Decimal("60.00"))
        self.assertEqual(refund.vat_percent, Decimal("25.5"))
        self.assertAlmostEqual(refund.vat_amount, Decimal(12.19), delta=Decimal("0.01"))
        self.assertEqual(refund.name, permit.customer.full_name)
        self.assertEqual(refund.status, RefundStatus.OPEN)

    @override_settings(DEBUG=True)
    @patch.object(OrderValidator, "validate_order")
    @freeze_time("2023-05-30")
    def test_subscription_cancellation_with_refund_prev_vat(self, mock_validate_order):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_order_item_id = "819daecd-5ebb-4a94-924e-9710069e9285"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        high_emission_vehicle = VehicleFactory(
            power_type=VehiclePowerTypeFactory(identifier="01", name="Bensin"),
        )
        permit_start_time = datetime.datetime(
            2023, 3, 16, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2023, 7, 15, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
            vehicle=high_emission_vehicle,
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit)
        order.save()
        unit_price = Decimal(60)
        product = ProductFactory(unit_price=unit_price)
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CONFIRMED,
        )
        OrderItemFactory(
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
            quantity=1,
            unit_price=unit_price,
            payment_unit_price=unit_price,
            vat=Decimal(0.24),
        )

        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CANCELLED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
            "orderItemId": talpa_order_item_id,
        }

        mock_validate_order.return_value = get_validated_order_data(
            talpa_order_id, order.order_items.first().talpa_order_item_id
        )

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription.refresh_from_db()
        subscription_order = subscription.order_items.first().order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(str(subscription_order.talpa_order_id), talpa_order_id)
        self.assertEqual(subscription.status, SubscriptionStatus.CANCELLED)
        order.refresh_from_db()
        self.assertEqual(subscription_order, order)
        self.assertEqual(subscription_order.status, OrderStatus.CANCELLED)
        self.assertEqual(permit.status, ParkingPermitStatus.VALID)
        refund = Refund.objects.filter(orders=order).first()
        self.assertEqual(refund.orders.first(), order)
        self.assertEqual(refund.amount, Decimal("60.00"))
        self.assertEqual(refund.vat_percent, Decimal("24.0"))
        self.assertAlmostEqual(refund.vat_amount, Decimal(11.61), delta=Decimal("0.01"))
        self.assertEqual(refund.name, permit.customer.full_name)
        self.assertEqual(refund.status, RefundStatus.OPEN)

    @override_settings(DEBUG=True)
    @patch.object(OrderValidator, "validate_order")
    @freeze_time("2023-05-30")
    def test_subscription_cancellation_already_cancelled(self, mock_validate_order):
        talpa_order_id = "d86ca61d-97e9-410a-a1e3-4894873b1b35"
        talpa_order_item_id = "819daecd-5ebb-4a94-924e-9710069e9285"
        talpa_subscription_id = "f769b803-0bd0-489d-aa81-b35af391f391"
        customer = CustomerFactory()
        permit_start_time = datetime.datetime(
            2023, 3, 16, 10, 00, 0, tzinfo=datetime.UTC
        )
        permit_end_time = datetime.datetime(2023, 7, 15, 23, 59, 0, tzinfo=datetime.UTC)
        permit = ParkingPermitFactory(
            status=ParkingPermitStatus.VALID,
            customer=customer,
            start_time=permit_start_time,
            end_time=permit_end_time,
        )
        order = OrderFactory(
            talpa_order_id=talpa_order_id,
            customer=customer,
            status=OrderStatus.CONFIRMED,
        )
        order.permits.add(permit)
        order.save()
        unit_price = Decimal(60)
        product = ProductFactory(unit_price=unit_price)
        subscription = SubscriptionFactory(
            talpa_subscription_id=talpa_subscription_id,
            status=SubscriptionStatus.CANCELLED,
        )
        OrderItemFactory(
            order=order,
            product=product,
            permit=permit,
            subscription=subscription,
        )

        url = reverse("parking_permits:subscription-notify")
        data = {
            "eventType": "SUBSCRIPTION_CANCELLED",
            "subscriptionId": talpa_subscription_id,
            "orderId": talpa_order_id,
            "orderItemId": talpa_order_item_id,
        }

        mock_validate_order.return_value = get_validated_order_data(
            talpa_order_id, order.order_items.first().talpa_order_item_id
        )

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        subscription.refresh_from_db()
        subscription_order = subscription.order_items.first().order
        self.assertEqual(str(subscription.talpa_subscription_id), talpa_subscription_id)
        self.assertEqual(str(subscription_order.talpa_order_id), talpa_order_id)
        self.assertEqual(subscription.status, SubscriptionStatus.CANCELLED)


@override_settings(
    OIDC_API_TOKEN_AUTH={
        "AUDIENCE": "test_audience",
        "API_SCOPE_PREFIX": "testprefix",
        "ISSUER": "http://localhost/openid",
        "TOKEN_AUTH_REQUIRE_SCOPE_PREFIX": True,
    },
    GDPR_API_QUERY_SCOPE="testprefix.gdprquery",
    GDPR_API_DELETE_SCOPE="testprefix.gdprdelete",
)
class ParkingPermitsGDPRAPIViewTestCase(APITestCase):
    CUSTOMER_SOURCE_ID = "profile-source-id"
    CUSTOMER_USER_UUID = "e3ae5afa-a20d-421f-899e-7758e6a06abe"

    def create_customer(self):
        user = UserFactory(uuid=self.CUSTOMER_USER_UUID)
        self.customer = CustomerFactory(
            user=user,
            source_system=SourceSystem.HELSINKI_PROFILE,
            source_id=self.CUSTOMER_SOURCE_ID,
        )
        ParkingPermitFactory(
            customer=self.customer,
            status=ParkingPermitStatus.CLOSED,
            end_time=tz.localtime(datetime.datetime(2020, 2, 1, tzinfo=datetime.UTC)),
        )
        return self.customer

    def assert_customer_anonymized(self):
        self.assertTrue(
            Customer.objects.filter(
                id=self.customer.id, user_id=None, is_anonymized=True
            ).exists()
        )
        # Permit should still exist due to anonymization
        self.assertTrue(ParkingPermit.objects.exists())

    def assert_customer_not_anonymized(self):
        self.assertTrue(
            Customer.objects.filter(
                id=self.customer.id,
                source_id=self.CUSTOMER_SOURCE_ID,
                is_anonymized=False,
            ).exists()
        )
        self.assertTrue(ParkingPermit.objects.exists())

    def get_auth_header(self, user, scopes, req_mock):
        audience = api_token_auth_settings.AUDIENCE
        issuer = api_token_auth_settings.ISSUER
        auth_field = api_token_auth_settings.API_AUTHORIZATION_FIELD
        config_url = f"{issuer}/.well-known/openid-configuration"
        jwks_url = f"{issuer}/jwks"
        configuration = {
            "issuer": issuer,
            "jwks_uri": jwks_url,
        }
        keys = {"keys": [rsa_key.public_key_jwk]}

        now = datetime.datetime.now()
        expire = now + datetime.timedelta(days=14)
        jwt_data = {
            "iss": issuer,
            "aud": audience,
            "sub": str(user.uuid),
            "iat": int(now.timestamp()),
            "exp": int(expire.timestamp()),
            auth_field: scopes,
        }
        encoded_jwt = jwt.encode(
            jwt_data, key=rsa_key.private_key_pem, algorithm=rsa_key.algorithm
        )

        req_mock.get(config_url, json=configuration)
        req_mock.get(jwks_url, json=keys)

        return f"{api_token_auth_settings.AUTH_SCHEME} {encoded_jwt}"

    @requests_mock.Mocker()
    def test_get_profile_should_return_customer_profile_detail(self, req_mock):
        customer = self.create_customer()
        auth_header = self.get_auth_header(
            customer.user, [settings.GDPR_API_QUERY_SCOPE], req_mock
        )
        url = reverse("parking_permits:gdpr_v1", kwargs={"id": customer.user.uuid})
        self.client.credentials(HTTP_AUTHORIZATION=auth_header)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    @requests_mock.Mocker()
    def test_get_profile_should_be_forbidden_with_wrong_scope(self, req_mock):
        customer = self.create_customer()
        auth_header = self.get_auth_header(
            customer.user, ["testprefix.invalid"], req_mock
        )
        url = reverse("parking_permits:gdpr_v1", kwargs={"id": customer.user.uuid})
        self.client.credentials(HTTP_AUTHORIZATION=auth_header)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    @requests_mock.Mocker()
    def test_delete_profile_should_anonymize_profile_and_related_data(self, req_mock):
        with freeze_time(datetime.datetime(2020, 1, 1)):
            customer = self.create_customer()

        with freeze_time(datetime.datetime(2022, 3, 1)):
            auth_header = self.get_auth_header(
                customer.user, [settings.GDPR_API_DELETE_SCOPE], req_mock
            )
            url = reverse("parking_permits:gdpr_v1", kwargs={"id": customer.user.uuid})
            self.client.credentials(HTTP_AUTHORIZATION=auth_header)
            response = self.client.delete(url)
            self.assertEqual(response.status_code, 204)
            self.assert_customer_anonymized()

    @requests_mock.Mocker()
    def test_delete_profile_should_be_forbidden_when_using_wrong_scope(self, req_mock):
        with freeze_time(datetime.datetime(2020, 1, 1)):
            customer = self.create_customer()

        with freeze_time(datetime.datetime(2022, 3, 1)):
            auth_header = self.get_auth_header(
                customer.user, ["testprefix.wrong_scope"], req_mock
            )
            url = reverse("parking_permits:gdpr_v1", kwargs={"id": customer.user.uuid})
            self.client.credentials(HTTP_AUTHORIZATION=auth_header)
            response = self.client.delete(url)
            self.assertEqual(response.status_code, 403)
            self.assert_customer_not_anonymized()

    @requests_mock.Mocker()
    def test_delete_profile_should_return_no_content_if_customer_cannot_be_deleted(
        self, req_mock
    ):
        with freeze_time(datetime.datetime(2020, 1, 1)):
            customer = self.create_customer()
            ParkingPermitFactory(
                customer=customer,
                status=ParkingPermitStatus.CLOSED,
                end_time=tz.localtime(
                    datetime.datetime(2020, 2, 1, tzinfo=datetime.UTC)
                ),
            )

        with freeze_time(datetime.datetime(2022, 1, 15)):
            auth_header = self.get_auth_header(
                customer.user, [settings.GDPR_API_DELETE_SCOPE], req_mock
            )
            url = reverse("parking_permits:gdpr_v1", kwargs={"id": customer.user.uuid})
            self.client.credentials(HTTP_AUTHORIZATION=auth_header)
            response = self.client.delete(url)
            self.assertEqual(response.status_code, 204)
            self.assert_customer_not_anonymized()

    @requests_mock.Mocker()
    def test_delete_profile_should_keep_profile_and_related_data_when_dry_run(
        self, req_mock
    ):
        with freeze_time(datetime.datetime(2020, 1, 1)):
            customer = self.create_customer()
            ParkingPermitFactory(
                customer=customer,
                status=ParkingPermitStatus.CLOSED,
                end_time=tz.localtime(
                    datetime.datetime(2020, 2, 1, tzinfo=datetime.UTC)
                ),
            )

        with freeze_time(datetime.datetime(2022, 3, 1)):
            auth_header = self.get_auth_header(
                customer.user, [settings.GDPR_API_DELETE_SCOPE], req_mock
            )
            url = reverse("parking_permits:gdpr_v1", kwargs={"id": customer.user.uuid})
            self.client.credentials(HTTP_AUTHORIZATION=auth_header)
            # make sure we do not deleted the profile when client specify different types of true values
            true_values = ["true", "True", "TRUE", "1", 1, True]
            for true_value in true_values:
                response = self.client.delete(url, data={"dry_run": true_value})
                self.assertEqual(response.status_code, 204)
                self.assert_customer_not_anonymized()
