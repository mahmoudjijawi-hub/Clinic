"""واجهات REST API الخاصة بالعيادات مع عزل كامل للبيانات."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from apps.common.permissions import IsClinicMember, IsClinicOwnerOrManager, IsSuperAdmin
from apps.common.responses import api_success
from .models import Clinic
from .serializers import ClinicSerializer, ClinicSettingsSerializer


class ClinicViewSet(viewsets.ModelViewSet):
    """
    عرض وإدارة العيادات:
    - Super Admin يرى ويدير جميع العيادات.
    - مستخدم العيادة يرى عيادته فقط.
    """

    serializer_class = ClinicSerializer

    def get_permissions(self):
        if self.action in {"create", "destroy"}:
            return [IsSuperAdmin()]
        if self.action in {"update", "partial_update", "update_settings"}:
            return [IsClinicOwnerOrManager()]
        return [IsClinicMember()]

    def get_queryset(self):
        user = self.request.user
        qs = Clinic.objects.select_related("owner", "settings")
        if user.is_superuser or user.role == "SUPER_ADMIN":
            return qs
        if not user.clinic_id:
            return qs.none()
        return qs.filter(id=user.clinic_id)

    @action(detail=False, methods=["get"], url_path="my-clinic")
    def my_clinic(self, request):
        """إرجاع بيانات العيادة الحالية للمستخدم المسجل دخوله."""
        clinic = self.get_queryset().first()
        if not clinic:
            return api_success(data={}, message="لا توجد عيادة مرتبطة بهذا الحساب.")
        return api_success(data=self.get_serializer(clinic).data)

    @action(detail=True, methods=["patch"], url_path="settings")
    def update_settings(self, request, pk=None):
        """تحديث إعدادات العيادة الحالية."""
        clinic = self.get_object()
        serializer = ClinicSettingsSerializer(clinic.settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(updated_by=request.user)
        return api_success(data=serializer.data, message="تم تحديث إعدادات العيادة بنجاح", http_status=status.HTTP_200_OK)
