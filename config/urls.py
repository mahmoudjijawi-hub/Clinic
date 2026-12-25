"""المسارات الرئيسية لمشروع Dental Clinic Management SaaS."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # الواجهة الرئيسية ولوحة التحكم
    path("", include("apps.dashboard.urls")),
    path("", include("apps.accounts.web_urls")),

    # لوحة Django Admin (للمطور/الصيانة فقط وليست الواجهة الرئيسية للمستخدم)
    path("django-admin/", admin.site.urls),

    # توثيق واجهات API
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),

    # نقاط النهاية REST API v1
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/clinics/", include("apps.clinics.urls")),
    path("api/v1/subscriptions/", include("apps.subscriptions.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
