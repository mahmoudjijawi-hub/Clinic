from django.urls import path
from . import web_views

app_name = "accounts"

urlpatterns = [
    path("staff/", web_views.staff_list, name="staff_list"),
    path("staff/add/", web_views.staff_create, name="staff_create"),
    path("staff/<uuid:user_id>/edit/", web_views.staff_edit, name="staff_edit"),
    path("staff/<uuid:user_id>/toggle/", web_views.staff_toggle_active, name="staff_toggle_active"),
    path("staff/permissions/", web_views.permissions_matrix, name="permissions_matrix"),
    path("profile/", web_views.profile_view, name="profile"),
    path("profile/change-password/", web_views.change_password_view, name="change_password"),
    path("settings/clinic/", web_views.clinic_settings_view, name="clinic_settings"),
    path("subscription/", web_views.subscription_info_view, name="subscription_info"),
]
