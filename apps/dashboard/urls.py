from django.urls import path
from .views import dashboard_index, login_view, logout_view

app_name = "dashboard"

urlpatterns = [
    path("", dashboard_index, name="index"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
]
