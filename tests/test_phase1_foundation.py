"""اختبارات المرحلة الأولى: العيادات، عزل البيانات، الحذف المرن، والاشتراكات."""
from decimal import Decimal
import pytest
from django.urls import reverse
from apps.clinics.models import Clinic
from apps.subscriptions.models import BillingCycle, SubscriptionStatus
from apps.subscriptions.services import renew_subscription


@pytest.mark.django_db
def test_clinic_creation_creates_settings_and_trial_subscription(clinic_a_and_owner):
    clinic, owner = clinic_a_and_owner
    assert clinic.id is not None
    assert owner.clinic_id == clinic.id
    assert hasattr(clinic, "settings")
    subscription = clinic.current_subscription
    assert subscription is not None
    assert subscription.status == SubscriptionStatus.TRIAL
    assert subscription.allows_write_access() is True


@pytest.mark.django_db
def test_soft_delete_preserves_clinic_record(clinic_a_and_owner):
    clinic, _ = clinic_a_and_owner
    clinic.delete()
    assert Clinic.objects.filter(id=clinic.id).exists() is False
    assert Clinic.all_objects.filter(id=clinic.id, is_deleted=True).exists() is True


@pytest.mark.django_db
def test_tenant_isolation_on_clinics_api(client, clinic_a_and_owner, clinic_b_and_owner):
    clinic_a, owner_a = clinic_a_and_owner
    clinic_b, _ = clinic_b_and_owner

    client.force_login(owner_a)
    response = client.get("/api/v1/clinics/")
    assert response.status_code == 200
    returned_ids = [item["id"] for item in response.json()["results"]]
    assert str(clinic_a.id) in returned_ids
    assert str(clinic_b.id) not in returned_ids


@pytest.mark.django_db
def test_subscription_renewal_activates_and_extends(clinic_a_and_owner):
    clinic, owner = clinic_a_and_owner
    sub = clinic.current_subscription
    old_end = sub.end_date

    renew_subscription(
        subscription=sub,
        billing_cycle=BillingCycle.MONTHLY,
        amount=Decimal("29.00"),
        payment_method="تحويل بنكي",
        reference_number="TXN-1001",
        approved_by=owner,
    )
    sub.refresh_from_db()
    assert sub.status == SubscriptionStatus.ACTIVE
    assert sub.end_date > old_end
    assert sub.payments.count() == 1
