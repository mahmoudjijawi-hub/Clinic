from django.urls import path
from . import views

app_name = "operations"

urlpatterns = [
    path("inventory/", views.inventory_list, name="inventory_list"),
    path("labs/", views.lab_list, name="lab_list"),
    path("suppliers/", views.supplier_list, name="supplier_list"),
    path("equipment/", views.equipment_list, name="equipment_list"),
    path("sterilization/", views.sterilization_list, name="sterilization_list"),
]
