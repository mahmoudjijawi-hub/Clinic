"""استعلامات القراءة الخاصة بالمستخدمين."""
from .models import User


def get_clinic_users(clinic):
    """إرجاع مستخدمي عيادة محددة فقط دون تسريب بيانات عيادات أخرى."""
    return User.objects.filter(clinic=clinic, is_deleted=False).order_by("-date_joined")
