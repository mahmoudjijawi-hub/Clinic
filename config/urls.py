"""المسارات الرئيسية الكاملة لمشروع Dental Clinic Management SaaS."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from apps.appointments import views as apt_views

urlpatterns = [
    # الواجهة الرئيسية ولوحة التحكم
    path("", include("apps.dashboard.urls")),
    path("", include("apps.accounts.web_urls")),

    # جميع وحدات النظام التشغيلية والطبية والمالية
    path("patients/", include("apps.patients.urls")),
    path("odontogram/", include("apps.odontogram.urls")),
    path("appointments/", include("apps.appointments.urls")),
    path("waiting-list/", apt_views.waiting_list_view, name="waiting_list"),
    path("clinic/<slug:clinic_slug>/book/", apt_views.online_booking_view, name="online_booking"),
    path("", include("apps.treatments.urls")),
    path("", include("apps.clinical.urls")),
    path("", include("apps.billing.urls")),
    path("", include("apps.operations.urls")),
    path("", include("apps.reports.urls")),

    # لوحة Django Admin (للمطور/الصيانة)
    path("django-admin/", admin.site.urls),

    # توثيق REST API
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
