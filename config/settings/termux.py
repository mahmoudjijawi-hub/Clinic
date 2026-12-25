"""إعدادات معاينة خفيفة باستخدام SQLite (مناسبة للتجربة على الجوال/Termux)."""
from .base import *  # noqa: F403,F401

DEBUG = True
ALLOWED_HOSTS = ["*"]
INSTALLED_APPS = [a for a in INSTALLED_APPS if a != "django_celery_beat"]  # noqa: F405

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
    }
}
