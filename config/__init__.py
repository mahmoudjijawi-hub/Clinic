# تفعيل Celery عند توفره فقط (لتسهيل المعاينة الخفيفة على الجوال/Termux)
try:
    from .celery import app as celery_app
    __all__ = ("celery_app",)
except ImportError:
    celery_app = None
