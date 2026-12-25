"""اختبارات المرحلة الثانية: الموظفون، عزل العيادات، الصلاحيات، وحدود الباقة."""
import pytest
from django.urls import reverse
from apps.accounts.models import ClinicRolePermission, User, UserRole
from apps.accounts.permissions_catalog import user_has_clinic_permission


@pytest.mark.django_db
def test_staff_list_is_isolated_per_clinic(client, clinic_a_and_owner, clinic_b_and_owner):
    _, owner_a = clinic_a_and_owner
    _, owner_b = clinic_b_and_owner

    client.force_login(owner_a)
    response = client.get(reverse("accounts:staff_list"))
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert owner_a.email in content
    assert owner_b.email not in content


@pytest.mark.django_db
def test_owner_cannot_edit_other_clinic_staff(client, clinic_a_and_owner, clinic_b_and_owner):
    _, owner_a = clinic_a_and_owner
    _, owner_b = clinic_b_and_owner

    client.force_login(owner_a)
    response = client.get(reverse("accounts:staff_edit", args=[owner_b.id]))
    assert response.status_code == 404


@pytest.mark.django_db
def test_custom_role_permission_overrides_default(clinic_a_and_owner):
    clinic_a, _ = clinic_a_and_owner
    receptionist = User.objects.create_user(
        email="rec@example.com",
        password="StrongPassword123!",
        first_name="منى",
        last_name="سعيد",
        clinic=clinic_a,
        role=UserRole.RECEPTIONIST,
    )
    assert user_has_clinic_permission(receptionist, "medical.view") is False

    ClinicRolePermission.objects.create(
        clinic=clinic_a,
        role=UserRole.RECEPTIONIST,
        permission_code="medical.view",
        is_allowed=True,
    )
    assert user_has_clinic_permission(receptionist, "medical.view") is True


@pytest.mark.django_db
def test_profile_and_subscription_pages_load(client, clinic_a_and_owner):
    _, owner_a = clinic_a_and_owner
    client.force_login(owner_a)
    assert client.get(reverse("accounts:profile")).status_code == 200
    assert client.get(reverse("accounts:change_password")).status_code == 200
    assert client.get(reverse("accounts:clinic_settings")).status_code == 200
    assert client.get(reverse("accounts:subscription_info")).status_code == 200
