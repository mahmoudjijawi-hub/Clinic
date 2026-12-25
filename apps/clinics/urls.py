from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ClinicViewSet

router = DefaultRouter()
router.register("", ClinicViewSet, basename="clinics")

urlpatterns = [
    path("", include(router.urls)),
]
