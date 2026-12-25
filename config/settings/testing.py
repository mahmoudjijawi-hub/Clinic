"""إعدادات بيئة الاختبارات باستخدام Pytest."""
from decouple import config
from .base import *  # noqa: F403,F401

DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

# يستخدم PostgreSQL إذا تم تحديد متغير USE_POSTGRES_FOR_TESTS=True، وإلا SQLite للسرعة أثناء الفحص
if config("USE_POSTGRES_FOR_TESTS", default=False, cast=bool):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": config("POSTGRES_DB", default="dental_clinic_test_db"),
            "USER": config("POSTGRES_USER", default="dental_user"),
            "PASSWORD": config("POSTGRES_PASSWORD", default="strong_password_here"),
            "HOST": config("POSTGRES_HOST", default="localhost"),
            "PORT": config("POSTGRES_PORT", default="5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
