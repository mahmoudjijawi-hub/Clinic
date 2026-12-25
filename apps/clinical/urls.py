from django.urls import path
from . import views

app_name = "clinical"

urlpatterns = [
    path("radiology/", views.radiology_list, name="radiology_list"),
    path("radiology/<uuid:file_id>/view/", views.download_medical_file, name="view_file"),
    path("prescriptions/", views.prescription_list, name="prescription_list"),
    path("prescriptions/add/", views.prescription_create, name="prescription_create"),
    path("prescriptions/<uuid:rx_id>/print/", views.prescription_print, name="prescription_print"),
]
