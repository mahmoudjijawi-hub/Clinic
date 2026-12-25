"""دوال مساعدة لعزل البيانات تلقائياً حسب العيادة الحالية للمستخدم."""


def get_active_clinic(user):
    """إرجاع العيادة الحالية المرتبطة بالمستخدم المسجل دخوله فقط."""
    if not user or not user.is_authenticated:
        return None
    return getattr(user, "clinic", None)


def scope_qs(queryset, user):
    """تصفية أي QuerySet ليعرض سجلات عيادة المستخدم فقط."""
    if not user or not user.is_authenticated:
        return queryset.none()
    if getattr(user, "is_super_admin", False) and not user.clinic_id:
        return queryset
    if not user.clinic_id:
        return queryset.none()
    return queryset.filter(clinic_id=user.clinic_id)
