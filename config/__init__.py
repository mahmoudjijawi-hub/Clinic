# تفعيل Celery عند بدء تشغيل Django
from .celery import app as celery_app

__all__ = ("celery_app",)
