"""صلاحيات Backend للتحقق من الدور وعضوية العيادة وحالة الاشتراك."""
from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """السماح فقط لصاحب منصة SaaS (Super Admin)."""

    message = "هذا الإجراء متاح فقط لصاحب المنصة."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_superuser or user.role == "SUPER_ADMIN"))


class IsClinicMember(BasePermission):
    """التحقق من انتماء المستخدم لعيادة نشطة وعزل البيانات."""

    message = "ليس لديك صلاحية للوصول إلى بيانات هذه العيادة."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_superuser or user.role == "SUPER_ADMIN":
            return True
        return bool(user.clinic_id and user.clinic.status == "ACTIVE")

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user.role == "SUPER_ADMIN":
            return True
        if not user.clinic_id:
            return False
        obj_clinic_id = getattr(obj, "clinic_id", None)
        if obj_clinic_id is not None:
            return obj_clinic_id == user.clinic_id
        # في حال كان الكائن هو العيادة نفسها
        return obj.id == user.clinic_id


class IsClinicOwnerOrManager(IsClinicMember):
    """السماح لمالك العيادة أو مديرها فقط."""

    message = "هذا الإجراء متاح لمالك العيادة أو مديرها فقط."

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        user = request.user
        return user.is_superuser or user.role in {"SUPER_ADMIN", "CLINIC_OWNER", "CLINIC_MANAGER"}


class RequireActiveSubscription(IsClinicMember):
    """منع العمليات التجارية إذا كان اشتراك العيادة منتهياً أو معلقاً."""

    message = "انتهى اشتراك العيادة أو تم تعليقه. يرجى تجديد الاشتراك للمتابعة."

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        user = request.user
        if user.is_superuser or user.role == "SUPER_ADMIN":
            return True
        subscription = user.clinic.current_subscription
        if not subscription:
            return False
        return subscription.allows_write_access()
