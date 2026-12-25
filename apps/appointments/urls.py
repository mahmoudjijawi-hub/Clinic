from django.urls import path
from . import views

app_name = "appointments"

urlpatterns = [
    path("", views.appointment_list, name="list"),
    path("api/events/", views.appointments_events_json, name="events_json"),
    path("add/", views.appointment_create, name="create"),
    path("<uuid:apt_id>/edit/", views.appointment_edit, name="edit"),
    path("<uuid:apt_id>/status/", views.update_appointment_status, name="update_status"),
]
