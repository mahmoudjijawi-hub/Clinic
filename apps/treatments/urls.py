from django.urls import path
from . import views

app_name = "treatments"

urlpatterns = [
    path("treatments/", views.treatment_list, name="list"),
    path("treatments/add/", views.treatment_create, name="create"),
    path("treatments/<uuid:plan_id>/status/", views.treatment_update_status, name="update_status"),
    path("visits/", views.visit_list, name="visit_list"),
    path("visits/add/", views.visit_create, name="visit_create"),
]
