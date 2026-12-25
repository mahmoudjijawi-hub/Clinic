"""تجهيز بيانات الاختبار الأساسية لنظام إدارة عيادات الأسنان."""
from decimal import Decimal
import pytest
from apps.subscriptions.models import Plan
from apps.clinics.services import create_clinic_with_owner


@pytest.fixture
def basic_plan(db):
    return Plan.objects.create(
        name="الباقة الأساسية",
        code="basic",
        monthly_price=Decimal("29.00"),
        yearly_price=Decimal("290.00"),
        max_users=3,
        max_doctors=1,
        features={"odontogram": False, "inventory": False},
    )


@pytest.fixture
def clinic_a_and_owner(db, basic_plan):
    return create_clinic_with_owner(
        clinic_name="Clinic Alpha",
        phone="+963900000001",
        email="alpha@example.com",
        owner_email="owner.a@example.com",
        owner_password="StrongPassword123!",
        owner_first_name="أحمد",
        owner_last_name="العلي",
        owner_phone="+963900000002",
        plan=basic_plan,
        trial_days=14,
    )


@pytest.fixture
def clinic_b_and_owner(db, basic_plan):
    return create_clinic_with_owner(
        clinic_name="Clinic Beta",
        phone="+963900000011",
        email="beta@example.com",
        owner_email="owner.b@example.com",
        owner_password="StrongPassword123!",
        owner_first_name="سارة",
        owner_last_name="الحسن",
        owner_phone="+963900000012",
        plan=basic_plan,
        trial_days=14,
    )
