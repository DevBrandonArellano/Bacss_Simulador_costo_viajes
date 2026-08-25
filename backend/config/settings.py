"""
Django settings for the Plataforma de Costos de Viaje project.
"""
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

DEBUG = env("DJANGO_DEBUG", default=True)

# El fallback inseguro solo es aceptable en desarrollo (DEBUG=True). En
# producción, si `DJANGO_SECRET_KEY` falta del entorno (o todavía tiene el
# valor de plantilla de `.env.example`), el arranque debe fallar en vez de
# correr silenciosamente con una clave conocida de antemano por cualquiera
# que lea el código fuente o el propio `.env.example` (compromete firma de
# sesiones, tokens de reseteo de contraseña y CSRF). Solo comprobar que la
# variable "existe" no alcanza: `.env.example` ya le da un valor no vacío
# (`change-me-in-production`) que alguien puede copiar tal cual a un `.env`
# real sin darse cuenta de que sigue siendo el placeholder.
_KNOWN_INSECURE_SECRET_KEYS = {"insecure-dev-key-change-me", "change-me-in-production"}
SECRET_KEY = env("DJANGO_SECRET_KEY", default="insecure-dev-key-change-me")
if not DEBUG and SECRET_KEY in _KNOWN_INSECURE_SECRET_KEYS:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY sigue en su valor de plantilla — configúrala con un secreto real "
        "antes de correr con DJANGO_DEBUG=False."
    )

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "corsheaders",
    # Project apps (section 74 — one Django app per bounded domain)
    "apps.core",
    "apps.accounts",
    "apps.vehicles",
    "apps.fuel",
    "apps.trips",
    "apps.costs",
    "apps.maintenance",
    "apps.ownership",
    "apps.comparisons",
    "apps.reports",
    "apps.analytics",
    "apps.integrations",
    "apps.api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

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

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Section 3/89: PostgreSQL from development onward, configured via env vars.
DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default="postgres://costos_viaje:costos_viaje@db:5432/costos_viaje",
    )
}

# Section 6: custom user model set from project start so preferences
# (currency, distance/consumption units, timezone, date format) can be
# attached in FASE 5 without a disruptive AUTH_USER_MODEL migration.
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Section 8: DRF API-only backend consumed by the React/TypeScript SPA.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
}

CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=["http://localhost:5173", "http://127.0.0.1:5173"],
)
CORS_ALLOW_CREDENTIALS = True
