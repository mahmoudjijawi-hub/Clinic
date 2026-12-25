from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("reports/", views.reports_index, name="index"),
    path("reports/export/invoices/", views.export_invoices_csv, name="export_invoices"),
    path("notifications/", views.notifications_center, name="notifications"),
    path("platform/", views.platform_admin_dashboard, name="platform_admin"),
]
