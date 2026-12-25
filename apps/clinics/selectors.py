"""استعلامات القراءة الخاصة بالعيادات."""
from .models import Clinic, ClinicStatus


def get_active_clinics():
    """إرجاع جميع العيادات النشطة مع بيانات المالك والإعدادات."""
    return Clinic.objects.select_related("owner", "settings").filter(status=ClinicStatus.ACTIVE)


def get_clinic_for_user(user):
    """إرجاع العيادة الخاصة بالمستخدم المسجل دخوله فقط."""
    if not user or not user.is_authenticated:
        return None
    if not user.clinic_id:
        return None
    return Clinic.objects.select_related("settings", "owner").filter(id=user.clinic_id).first()
