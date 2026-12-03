import secrets

from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class TalpaWebhookPrincipal:
    @property
    def is_authenticated(self) -> bool:
        return True


class TalpaWebhookAuthentication(BaseAuthentication):
    def authenticate(self, request):
        api_key = request.headers.get("webhook-api-key") or request.headers.get(
            "webhook-api-key"
        )
        if not api_key:
            return None

        expected_key = settings.TALPA_WEBHOOK_API_KEY
        if not secrets.compare_digest(
            api_key.encode("utf-8"), expected_key.encode("utf-8")
        ):
            raise AuthenticationFailed("Invalid webhook API key.")

        return TalpaWebhookPrincipal(), None

    def authenticate_header(self, request):
        return "Webhook"
