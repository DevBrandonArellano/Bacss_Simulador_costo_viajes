"""
Django settings for the Plataforma de Costos de Viaje project.

This is a FASE 4 skeleton: project wiring, installed apps, database and
REST framework configuration. Business logic/models are added app by app
in later phases (section 99 — incremental development).
"""
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DJANGO_DEBUG=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("DJANGO_SECRET_KEY", default="insecure-dev-key-change-me")
# Default seguro (False): si se despliega sin fijar DJANGO_DEBUG, Django no
# debe exponer tracebacks completos. env.bool() fuerza el cast a booleano en
# vez de depender del schema de arriba (antes registraba la key "DEBUG",
# que no coincide con "DJANGO_DEBUG" y por eso nunca se aplicaba el cast).
DEBUG = env.bool("DJANGO_DEBUG", default=False)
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

# Sección 3/89: PostgreSQL desde el desarrollo en adelante, configurado vía env vars.
DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default="postgres://costos_viaje:costos_viaje@db:5432/costos_viaje",
    )
}

# Sección 6: modelo de usuario personalizado definido desde el inicio del
# proyecto para poder agregar preferencias (moneda, unidades de
# distancia/consumo, zona horaria, formato de fecha) en la FASE 5 sin una
# migración disruptiva de AUTH_USER_MODEL.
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

# Sección 8: backend DRF de solo API, consumido por el SPA de React/TypeScript.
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

# Sección 89/decisión pendiente: JWT vs session+cookie auth se decide en la
# FASE 5 (Usuarios). SessionAuthentication arriba es un placeholder.

CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=["http://localhost:5173", "http://127.0.0.1:5173"],
)
CORS_ALLOW_CREDENTIALS = True
