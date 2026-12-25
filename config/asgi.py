"""إعداد ASGI لدعم الاتصالات غير المتزامنة مستقبلاً."""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
application = get_asgi_application()
