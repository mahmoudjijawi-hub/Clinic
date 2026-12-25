"""منطق الأعمال الخاص بإنشاء وإدارة العيادات."""
from django.db import transaction
from apps.accounts.models import User, UserRole
from apps.subscriptions.services import create_trial_subscription
from .models import Clinic, ClinicSettings, ClinicStatus


@transaction.atomic
def create_clinic_with_owner(
    *,
    clinic_name: str,
    phone: str,
    email: str,
    owner_email: str,
    owner_password: str,
    owner_first_name: str,
    owner_last_name: str,
    owner_phone: str,
    plan=None,
    trial_days: int = 14,
    created_by=None,
    **clinic_kwargs,
) -> tuple[Clinic, User]:
    """
    إنشاء عيادة جديدة مع إعداداتها الافتراضية وحساب صاحب العيادة
    واشتراك تجريبي اختياري داخل معاملة ذرية واحدة.
    """
    clinic = Clinic.objects.create(
        clinic_name=clinic_name,
        phone=phone,
        email=email,
        created_by=created_by,
        **clinic_kwargs,
    )

    ClinicSettings.objects.create(
        clinic=clinic,
        working_days=[0, 1, 2, 3, 4, 6],
        created_by=created_by,
    )

    owner = User.objects.create_user(
        email=owner_email,
        password=owner_password,
        first_name=owner_first_name,
        last_name=owner_last_name,
        phone=owner_phone,
        clinic=clinic,
        role=UserRole.CLINIC_OWNER,
        created_by=created_by,
    )

    clinic.owner = owner
    clinic.save(update_fields=["owner", "updated_at"])

    if plan is not None:
        create_trial_subscription(
            clinic=clinic,
            plan=plan,
            trial_days=trial_days,
            created_by=created_by,
        )

    return clinic, owner


def update_clinic_status(*, clinic: Clinic, new_status: str, updated_by=None) -> Clinic:
    """تغيير حالة العيادة (نشطة / معلقة / مؤرشفة) مع حفظ من قام بالتعديل."""
    if new_status not in ClinicStatus.values:
        raise ValueError("حالة العيادة غير صالحة.")
    clinic.status = new_status
    clinic.updated_by = updated_by
    clinic.save(update_fields=["status", "updated_by", "updated_at"])
    return clinic
