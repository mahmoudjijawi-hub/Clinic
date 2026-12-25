"""منطق الأعمال الخاص بالمستخدمين والصلاحيات."""
from django.core.exceptions import ValidationError
from .models import User, UserRole


def create_clinic_user(*, clinic, email: str, password: str, role: str, created_by=None, **extra_fields) -> User:
    """إنشاء مستخدم مرتبط بعيادة محددة مع التحقق من الدور وحدود الباقة."""
    if role == UserRole.SUPER_ADMIN:
        raise ValidationError("لا يمكن إنشاء مستخدم بدور مدير المنصة داخل عيادة.")

    subscription = clinic.current_subscription
    if subscription and subscription.plan.max_users:
        current_count = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True).count()
        if current_count >= subscription.plan.max_users:
            raise ValidationError("تم الوصول إلى الحد الأقصى لعدد المستخدمين المسموح به في باقتك الحالية.")

    return User.objects.create_user(
        email=email,
        password=password,
        clinic=clinic,
        role=role,
        created_by=created_by,
        **extra_fields,
    )
