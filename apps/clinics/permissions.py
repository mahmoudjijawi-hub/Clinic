"""صلاحيات خاصة بإدارة العيادات."""
from apps.common.permissions import IsSuperAdmin, IsClinicMember, IsClinicOwnerOrManager

__all__ = ["IsSuperAdmin", "IsClinicMember", "IsClinicOwnerOrManager"]
