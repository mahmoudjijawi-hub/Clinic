from django.urls import path
from . import views

app_name = "odontogram"

urlpatterns = [
    path("", views.odontogram_index, name="index"),
    path("patient/<uuid:patient_id>/", views.patient_odontogram, name="patient_chart"),
    path("patient/<uuid:patient_id>/save/", views.save_tooth_status, name="save_tooth"),
]
