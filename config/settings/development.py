"""إعدادات بيئة التطوير المحلية."""
from decouple import config
from .base import *  # noqa: F403,F401

DEBUG = config("DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="localhost,127.0.0.1",
    cast=lambda v: [s.strip() for s in v.split(",") if s.strip()],
)

# الاتصال بقاعدة بيانات PostgreSQL
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("POSTGRES_DB", default="dental_clinic_db"),
        "USER": config("POSTGRES_USER", default="dental_user"),
        "PASSWORD": config("POSTGRES_PASSWORD", default="strong_password_here"),
        "HOST": config("POSTGRES_HOST", default="localhost"),
        "PORT": config("POSTGRES_PORT", default="5432"),
    }
}

EMAIL_BACKEND = config(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)
