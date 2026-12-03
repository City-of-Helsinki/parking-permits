import json
import re
from os import environ as os_environ
from os import path
from pathlib import Path

import dj_database_url
import environ
import helusers.defaults
import sentry_sdk
from corsheaders.defaults import default_headers
from django.core.exceptions import ImproperlyConfigured
from sentry_sdk.integrations.django import DjangoIntegration
from sentry_sdk.types import SamplingContext

from parking_permits.sentry import before_send as sentry_before_send

GDAL_LIBRARY_PATH = os_environ.get("GDAL_LIBRARY_PATH")
GEOS_LIBRARY_PATH = os_environ.get("GEOS_LIBRARY_PATH")


def parse_cors_allowed_origin_regexes(value):
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        parsed = value
    if parsed == "":
        parsed = []
    elif not isinstance(parsed, list):
        parsed = [parsed]
    for pattern in parsed:
        re.compile(pattern)
    return parsed


env = environ.Env(
    DEBUG=(bool, False),
    DEPLOYMENT_ENVIRONMENT=(str, ""),
    LOCAL_ADMIN_ROLES_ENABLED=(bool, False),
    DEBUG_MAILPIT=(bool, False),
    SECURE_PROXY_SSL_HEADER=(tuple, None),
    SECRET_KEY=(str, ""),
    ALLOWED_HOSTS=(list, ["*"]),
    CORS_ALLOWED_ORIGINS=(list, ["http://localhost:3000"]),
    CORS_ALLOWED_ORIGIN_REGEXES=(parse_cors_allowed_origin_regexes, []),
    CSRF_TRUSTED_ORIGINS=(list, ["https://*.hel.fi", "https://*.hel.ninja"]),
    DATABASE_URL=(str, "sqlite:////tmp/my-tmp-sqlite.db"),
    DATABASE_PASSWORD=(str, ""),
    TALPA_NAMESPACE=(str, "asukaspysakointi"),
    TALPA_API_KEY=(str, ""),
    TALPA_WEBHOOK_API_KEY=(str, ""),
    TALPA_MERCHANT_EXPERIENCE_API=(
        str,
        "",
    ),
    TALPA_PRODUCT_EXPERIENCE_API=(str, ""),
    TALPA_ORDER_EXPERIENCE_API=(str, ""),
    TALPA_ORDER_PAYMENT_MAX_PERIOD_MINS=(int, 15),
    TALPA_ORDER_PAYMENT_WEBHOOK_WAIT_BUFFER_MINS=(int, 0),
    TALPA_WEBHOOK_WAIT_BUFFER_SECONDS=(int, 5),
    TALPA_SUBSCRIPTION_PERIOD_UNIT=(str, "monthly"),
    TALPA_DEFAULT_ACCOUNTING_COMPANY_CODE=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_VAT_CODE=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_INTERNAL_ORDER=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_PROFIT_CENTER=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_BALANCE_PROFIT_CENTER=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_PROJECT=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_OPERATION_AREA=(str, ""),
    TALPA_DEFAULT_ACCOUNTING_MAIN_LEDGER_ACCOUNT=(str, ""),
    KAMI_URL=(str, "https://kartta.hel.fi/ws/geoserver/avoindata/wfs"),
    OPEN_CITY_PROFILE_GRAPHQL_API=(str, "https://profile-api.test.hel.ninja/graphql/"),
    TOKEN_AUTH_ACCEPTED_AUDIENCE=(list, []),
    TOKEN_AUTH_ACCEPTED_SCOPE_PREFIX=(list, []),
    TOKEN_AUTH_AUTHSERVER_URL=(list, []),
    TOKEN_AUTH_REQUIRE_SCOPE_PREFIX=(str, ""),
    TOKEN_AUTH_API_AUTHORIZATION_FIELD=(list, []),
    HELUSERS_BACK_CHANNEL_LOGOUT_ENABLED=(bool, False),
    HELUSERS_PASSWORD_LOGIN_DISABLED=(bool, False),
    HELUSERS_USER_MIGRATE_ENABLED=(bool, False),
    SOCIAL_AUTH_TUNNISTAMO_KEY=(str, ""),
    SOCIAL_AUTH_TUNNISTAMO_OIDC_ENDPOINT=(str, ""),
    SOCIAL_AUTH_TUNNISTAMO_SECRET=(str, ""),
    GDPR_API_QUERY_SCOPE=(str, ""),
    GDPR_API_DELETE_SCOPE=(str, ""),
    PARKKIHUBI_DOMAIN=(str, ""),
    PARKKIHUBI_PERMIT_SERIES=(str, ""),
    PARKKIHUBI_TOKEN=(str, ""),
    PARKKIHUBI_OPERATOR_ENDPOINT=(str, ""),
    DEBUG_SKIP_PARKKIHUBI_SYNC=(bool, False),
    PERMIT_EXTENSIONS_ENABLED=(bool, False),
    TRAFICOM_MOCK=(bool, False),
    TRAFICOM_ENDPOINT=(str, ""),
    TRAFICOM_USERNAME=(str, ""),
    TRAFICOM_PASSWORD=(str, ""),
    TRAFICOM_SANOMA_TYYPPI=(str, ""),
    TRAFICOM_SOVELLUS=(str, ""),
    TRAFICOM_YMPARISTO=(str, ""),
    TRAFICOM_ASIAKAS=(str, ""),
    TRAFICOM_SOKU_TUNNUS=(str, ""),
    TRAFICOM_PALVELU_TUNNUS=(str, ""),
    TRAFICOM_VERIFY_SSL=(bool, True),
    TRAFICOM_CHECK=(bool, True),
    TRAFICOM_USE_LEGACY_VEHICLE_FETCH=(bool, True),
    HELSINKI_ADDRESS_CHECK=(bool, True),
    DVV_PERSONAL_INFO_URL=(str, ""),
    DVV_USERNAME=(str, ""),
    DVV_PASSWORD=(str, ""),
    DVV_SOSONIMI=(str, ""),
    DVV_LOPPUKAYTTAJA=(str, ""),
    DVV_UPDATE_USER_PROFILE_DATA=(bool, True),
    EMAIL_USE_TLS=(bool, False),
    EMAIL_HOST=(str, "localhost"),
    EMAIL_HOST_USER=(str, ""),
    EMAIL_HOST_PASSWORD=(str, ""),
    EMAIL_PORT=(int, 25),
    EMAIL_TIMEOUT=(int, 15),
    DEFAULT_FROM_EMAIL=(str, "Pysäköintitunnukset <noreply_pysakointitunnus@hel.fi>"),
    THIRD_PARTY_PARKING_PROVIDER_EMAILS=(list, []),
    MAILER_USE_FILE_LOCK=(bool, False),
    MAILER_LOCK_PATH=(str, "/tmp"),
    MAILER_EMAIL_MAX_BATCH=(int, 200),
    MAILER_EMAIL_THROTTLE=(int, 1),
    FIELD_ENCRYPTION_KEYS=(str, ""),
    SENTRY_DSN=(str, ""),
    SENTRY_ENVIRONMENT=(str, "local"),
    SENTRY_PROFILE_SESSION_SAMPLE_RATE=(float, None),
    SENTRY_RELEASE=(str, None),
    SENTRY_TRACES_SAMPLE_RATE=(float, None),
    SENTRY_TRACES_IGNORE_PATHS=(list, ["/healthz", "/readiness"]),
    AUDIT_LOG_ENV=(str, ""),
    AUDIT_LOG_ES_URL=(str, ""),
    AUDIT_LOG_ES_USERNAME=(str, ""),
    AUDIT_LOG_ES_PASSWORD=(str, ""),
    AUDIT_LOG_ES_INDEX=(str, ""),
)

if path.exists(".env"):
    environ.Env().read_env(".env")

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = env("DEBUG")
DEPLOYMENT_ENVIRONMENT = env("DEPLOYMENT_ENVIRONMENT")
LOCAL_ADMIN_ROLES_ENABLED = env("LOCAL_ADMIN_ROLES_ENABLED")
if LOCAL_ADMIN_ROLES_ENABLED and DEPLOYMENT_ENVIRONMENT not in {
    "development",
    "review",
}:
    raise ImproperlyConfigured(
        "LOCAL_ADMIN_ROLES_ENABLED requires DEPLOYMENT_ENVIRONMENT to be "
        "'development' or 'review'."
    )
SECRET_KEY = env("SECRET_KEY")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env("CSRF_TRUSTED_ORIGINS")

AUTH_USER_MODEL = "users.User"
AUTHENTICATION_BACKENDS = [
    "helusers.tunnistamo_oidc.TunnistamoOIDCAuth",
    "helusers.auth.HelusersModelBackend",
]
HELUSERS_PASSWORD_LOGIN_DISABLED = env("HELUSERS_PASSWORD_LOGIN_DISABLED")
LOGOUT_REDIRECT_URL = "/admin/"
SESSION_SERIALIZER = "helusers.sessions.TunnistamoOIDCSerializer"
SOCIAL_AUTH_PIPELINE = helusers.defaults.SOCIAL_AUTH_PIPELINE
SOCIAL_AUTH_TUNNISTAMO_KEY = env("SOCIAL_AUTH_TUNNISTAMO_KEY")
SOCIAL_AUTH_TUNNISTAMO_OIDC_ENDPOINT = env("SOCIAL_AUTH_TUNNISTAMO_OIDC_ENDPOINT")
SOCIAL_AUTH_TUNNISTAMO_SECRET = env("SOCIAL_AUTH_TUNNISTAMO_SECRET")

SRID = 4326
KAMI_URL = env("KAMI_URL")
OPEN_CITY_PROFILE_GRAPHQL_API = env("OPEN_CITY_PROFILE_GRAPHQL_API")

INSTALLED_APPS = [
    "helusers.apps.HelusersConfig",
    "helusers.apps.HelusersAdminConfig",
    "django.contrib.gis",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    # disable Django’s static file handling during development
    # so that whitenoise can take over
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    "social_django",
    "ariadne_django",
    "django_extensions",
    "corsheaders",
    "helsinki_health_endpoints",
    "parking_permits",
    "users",
    "rest_framework",
    "rest_framework_api_key",
    "django_db_logger",
    "audit_logger",
    "drf_yasg",
    "django_crontab",
    "encrypted_fields",
    "mailer",
    "logger_extra",
    "resilient_logger",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoiseMiddleware should be above all and just below SecurityMiddleware
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "logger_extra.middleware.XRequestIdMiddleware",
]

FIELD_ENCRYPTION_KEYS = [env("FIELD_ENCRYPTION_KEYS")]

ROOT_URLCONF = "project.urls"

LOCALE_PATHS = [path.join(BASE_DIR, "locale")]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "project.wsgi.application"

DATABASES = {"default": dj_database_url.parse(env("DATABASE_URL"))}

if env("DATABASE_PASSWORD"):
    DATABASES["default"]["PASSWORD"] = env("DATABASE_PASSWORD")

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",  # noqa: E501
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "fi"

TIME_ZONE = "Europe/Helsinki"

USE_I18N = True

USE_TZ = True


STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static-files"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# API documentation
SWAGGER_SETTINGS = {
    "SECURITY_DEFINITIONS": {
        "TalpaWebhookApiKey": {
            "type": "apiKey",
            "name": "webhook-api-key",
            "in": "header",
        }
    }
}

# SESSIONS/CSRF
CSRF_USE_SESSIONS = True
SESSION_COOKIE_SECURE = True

SECURE_PROXY_SSL_HEADER = env("SECURE_PROXY_SSL_HEADER")

# FOR TALPA
NAMESPACE = env("TALPA_NAMESPACE")
TALPA_MERCHANT_EXPERIENCE_API = env("TALPA_MERCHANT_EXPERIENCE_API")
TALPA_PRODUCT_EXPERIENCE_API = env("TALPA_PRODUCT_EXPERIENCE_API")
TALPA_ORDER_EXPERIENCE_API = env("TALPA_ORDER_EXPERIENCE_API")
TALPA_API_KEY = env("TALPA_API_KEY")

TALPA_WEBHOOK_API_KEY = env("TALPA_WEBHOOK_API_KEY")
if not TALPA_WEBHOOK_API_KEY.strip():
    raise ImproperlyConfigured("TALPA_WEBHOOK_API_KEY must be configured.")

TALPA_SUBSCRIPTION_PERIOD_UNIT = env("TALPA_SUBSCRIPTION_PERIOD_UNIT")
TALPA_ORDER_PAYMENT_MAX_PERIOD_MINS = env("TALPA_ORDER_PAYMENT_MAX_PERIOD_MINS")
TALPA_ORDER_PAYMENT_WEBHOOK_WAIT_BUFFER_MINS = env(
    "TALPA_ORDER_PAYMENT_WEBHOOK_WAIT_BUFFER_MINS"
)
TALPA_WEBHOOK_WAIT_BUFFER_SECONDS = env("TALPA_WEBHOOK_WAIT_BUFFER_SECONDS")
TALPA_DEFAULT_ACCOUNTING_COMPANY_CODE = env("TALPA_DEFAULT_ACCOUNTING_COMPANY_CODE")
TALPA_DEFAULT_ACCOUNTING_VAT_CODE = env("TALPA_DEFAULT_ACCOUNTING_VAT_CODE")
TALPA_DEFAULT_ACCOUNTING_INTERNAL_ORDER = env("TALPA_DEFAULT_ACCOUNTING_INTERNAL_ORDER")
TALPA_DEFAULT_ACCOUNTING_PROFIT_CENTER = env("TALPA_DEFAULT_ACCOUNTING_PROFIT_CENTER")
TALPA_DEFAULT_ACCOUNTING_BALANCE_PROFIT_CENTER = env(
    "TALPA_DEFAULT_ACCOUNTING_BALANCE_PROFIT_CENTER"
)
TALPA_DEFAULT_ACCOUNTING_PROJECT = env("TALPA_DEFAULT_ACCOUNTING_PROJECT")
TALPA_DEFAULT_ACCOUNTING_OPERATION_AREA = env("TALPA_DEFAULT_ACCOUNTING_OPERATION_AREA")
TALPA_DEFAULT_ACCOUNTING_MAIN_LEDGER_ACCOUNT = env(
    "TALPA_DEFAULT_ACCOUNTING_MAIN_LEDGER_ACCOUNT"
)

# PARKKIHUBI
PARKKIHUBI_DOMAIN = env("PARKKIHUBI_DOMAIN")
PARKKIHUBI_PERMIT_SERIES = env("PARKKIHUBI_PERMIT_SERIES")
PARKKIHUBI_TOKEN = env("PARKKIHUBI_TOKEN")
PARKKIHUBI_OPERATOR_ENDPOINT = env("PARKKIHUBI_OPERATOR_ENDPOINT")

# TRAFICOM
TRAFICOM_MOCK = env("TRAFICOM_MOCK")
TRAFICOM_ENDPOINT = env("TRAFICOM_ENDPOINT")
TRAFICOM_USERNAME = env("TRAFICOM_USERNAME")
TRAFICOM_PASSWORD = env("TRAFICOM_PASSWORD")
TRAFICOM_SANOMA_TYYPPI = env("TRAFICOM_SANOMA_TYYPPI")
TRAFICOM_SOVELLUS = env("TRAFICOM_SOVELLUS")
TRAFICOM_YMPARISTO = env("TRAFICOM_YMPARISTO")
TRAFICOM_ASIAKAS = env("TRAFICOM_ASIAKAS")
TRAFICOM_SOKU_TUNNUS = env("TRAFICOM_SOKU_TUNNUS")
TRAFICOM_PALVELU_TUNNUS = env("TRAFICOM_PALVELU_TUNNUS")
TRAFICOM_VERIFY_SSL = env("TRAFICOM_VERIFY_SSL")
TRAFICOM_CHECK = env("TRAFICOM_CHECK")
TRAFICOM_USE_LEGACY_VEHICLE_FETCH = env("TRAFICOM_USE_LEGACY_VEHICLE_FETCH")
HELSINKI_ADDRESS_CHECK = env("HELSINKI_ADDRESS_CHECK")

# PARKING PERMIT EXTENSIONS
PERMIT_EXTENSIONS_ENABLED = env("PERMIT_EXTENSIONS_ENABLED")

# CORS
CORS_ALLOWED_ORIGINS = env("CORS_ALLOWED_ORIGINS")
CORS_ALLOWED_ORIGIN_REGEXES = env("CORS_ALLOWED_ORIGIN_REGEXES")
CORS_ALLOW_HEADERS = list(default_headers) + [
    "x-authorization",  # for passing Helsinki Profile API token form frontend
    "baggage",
    "sentry-trace",
]

# OIDC auth
OIDC_API_TOKEN_AUTH = {
    "AUDIENCE": env("TOKEN_AUTH_ACCEPTED_AUDIENCE"),
    "API_SCOPE_PREFIX": env("TOKEN_AUTH_ACCEPTED_SCOPE_PREFIX"),
    "ISSUER": env("TOKEN_AUTH_AUTHSERVER_URL"),
    "REQUIRE_API_SCOPE_FOR_AUTHENTICATION": env("TOKEN_AUTH_REQUIRE_SCOPE_PREFIX"),
    "API_AUTHORIZATION_FIELD": env("TOKEN_AUTH_API_AUTHORIZATION_FIELD"),
}
HELUSERS_BACK_CHANNEL_LOGOUT_ENABLED = env("HELUSERS_BACK_CHANNEL_LOGOUT_ENABLED")
HELUSERS_USER_MIGRATE_ENABLED = env("HELUSERS_USER_MIGRATE_ENABLED")

MAX_ALLOWED_USER_PERMIT = 2
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "context": {
            "()": "logger_extra.filter.LoggerContextFilter",
        },
        "validation_error_summary": {
            "()": "parking_permits.log_filters.ValidationErrorSummaryFilter",
        },
    },
    "formatters": {
        "json": {
            "()": "logger_extra.formatter.JSONFormatter",
        }
    },
    "handlers": {
        "db_log": {
            "level": "DEBUG",
            "class": "django_db_logger.db_log_handler.DatabaseLogHandler",
        },
        "console": {
            "level": "INFO",
            "class": "logging.StreamHandler",
            "formatter": "json",
            "filters": ["context"],
        },
        "audit_log": {
            "level": "DEBUG",
            "class": "audit_logger.db_log_handler.AuditLogHandler",
        },
    },
    "loggers": {
        "db": {"handlers": ["db_log"], "level": "DEBUG", "propagate": False},
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "helusers": {"handlers": ["console"], "level": "DEBUG", "propagate": False},
        "audit": {"handlers": ["audit_log"], "level": "DEBUG", "propagate": False},
        "ariadne": {"filters": ["validation_error_summary"]},
    },
}

CRONJOBS = [
    ("22 00 * * *", "parking_permits.cron.automatic_expiration_of_permits"),
    ("59 23 * * *", "parking_permits.cron.automatic_remove_obsolete_customer_data"),
    ("*/30 * * * *", "parking_permits.cron.automatic_syncing_of_permits_to_parkkihubi"),
    (
        "0 8 * * 1",
        "parking_permits.cron.automatic_expiration_remind_notification_of_permits",
    ),
    ("*/15 * * * *", "parking_permits.cron.handle_announcement_emails"),
]

# GDPR API
GDPR_API_MODEL = "parking_permits.Customer"
GDPR_API_QUERY_SCOPE = env("GDPR_API_QUERY_SCOPE")
GDPR_API_DELETE_SCOPE = env("GDPR_API_DELETE_SCOPE")


# DVV integration
DVV_PERSONAL_INFO_URL = env("DVV_PERSONAL_INFO_URL")
DVV_USERNAME = env("DVV_USERNAME")
DVV_PASSWORD = env("DVV_PASSWORD")
DVV_SOSONIMI = env("DVV_SOSONIMI")
DVV_LOPPUKAYTTAJA = env("DVV_LOPPUKAYTTAJA")
DVV_UPDATE_USER_PROFILE_DATA = env("DVV_UPDATE_USER_PROFILE_DATA")

# Email configuration
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS")
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_PORT = env.int("EMAIL_PORT")
EMAIL_TIMEOUT = env.int("EMAIL_TIMEOUT")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL")
THIRD_PARTY_PARKING_PROVIDER_EMAILS = env("THIRD_PARTY_PARKING_PROVIDER_EMAILS")
EMAIL_BACKEND = "mailer.backend.DbBackend"
MAILER_USE_FILE_LOCK = env("MAILER_USE_FILE_LOCK")
MAILER_LOCK_PATH = env("MAILER_LOCK_PATH")
MAILER_EMAIL_MAX_BATCH = env("MAILER_EMAIL_MAX_BATCH")
MAILER_EMAIL_THROTTLE = env("MAILER_EMAIL_THROTTLE")

SENTRY_RELEASE = env("SENTRY_RELEASE")
SENTRY_TRACES_SAMPLE_RATE = env("SENTRY_TRACES_SAMPLE_RATE")
SENTRY_TRACES_IGNORE_PATHS = env.list("SENTRY_TRACES_IGNORE_PATHS")


def sentry_traces_sampler(sampling_context: SamplingContext) -> float:
    request_path = sampling_context.get("wsgi_environ", {}).get("PATH_INFO", "")
    if request_path.rstrip("/") in {
        ignored_path.rstrip("/") for ignored_path in SENTRY_TRACES_IGNORE_PATHS
    }:
        return 0.0
    if (parent_sampled := sampling_context.get("parent_sampled")) is not None:
        return float(parent_sampled)
    return SENTRY_TRACES_SAMPLE_RATE or 0.0


if env("SENTRY_DSN"):
    sentry_sdk.init(
        dsn=env("SENTRY_DSN"),
        environment=env("SENTRY_ENVIRONMENT"),
        release=SENTRY_RELEASE,
        send_default_pii=True,
        integrations=[DjangoIntegration()],
        before_send=sentry_before_send,
        traces_sampler=sentry_traces_sampler,
        profile_session_sample_rate=env("SENTRY_PROFILE_SESSION_SAMPLE_RATE"),
        profile_lifecycle="trace",
    )

# Audit logging through django-resilient-logger
RESILIENT_LOGGER = {
    "origin": "parking_permits",
    "environment": env("AUDIT_LOG_ENV"),
    "sources": [{"class": "resilient_logger.sources.ResilientLogSource"}],
    "targets": [
        {
            "class": "resilient_logger.targets.ElasticsearchLogTarget",
            "es_url": env("AUDIT_LOG_ES_URL"),
            "es_username": env("AUDIT_LOG_ES_USERNAME"),
            "es_password": env("AUDIT_LOG_ES_PASSWORD"),
            "es_index": env("AUDIT_LOG_ES_INDEX"),
            "required": True,
        }
    ],
    "batch_limit": 5000,
    "chunk_size": 500,
    "submit_unsent_entries": True,
    "clear_sent_entries": True,
}

# Debug

# Skip Parkkihubi sync on permit create/update.
DEBUG_SKIP_PARKKIHUBI_SYNC = env("DEBUG_SKIP_PARKKIHUBI_SYNC")

if DEBUG:
    DEBUG_MAILPIT = env("DEBUG_MAILPIT")
    if DEBUG_MAILPIT:
        EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    else:
        EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
