"""واجهات REST API للباقات والاشتراكات."""
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from apps.common.permissions import IsClinicMember, IsSuperAdmin
from apps.common.responses import api_success
from .models import Plan, Subscription
from .serializers import PlanSerializer, SubscriptionSerializer


class PlanViewSet(viewsets.ModelViewSet):
    """عرض الباقات للجميع وإدارتها لصاحب المنصة فقط."""

    queryset = Plan.objects.filter(is_active=True)
    serializer_class = PlanSerializer

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [permissions.IsAuthenticated()]
        return [IsSuperAdmin()]


class SubscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    """عرض الاشتراكات مع عزل كامل حسب العيادة."""

    serializer_class = SubscriptionSerializer
    permission_classes = [IsClinicMember]

    def get_queryset(self):
        user = self.request.user
        qs = Subscription.objects.select_related("clinic", "plan")
        if user.is_superuser or user.role == "SUPER_ADMIN":
            return qs
        if not user.clinic_id:
            return qs.none()
        return qs.filter(clinic_id=user.clinic_id)

    @action(detail=False, methods=["get"], url_path="current")
    def current(self, request):
        subscription = self.get_queryset().order_by("-start_date", "-created_at").first()
        if not subscription:
            return api_success(data={}, message="لا يوجد اشتراك حالي.")
        return api_success(data=self.get_serializer(subscription).data)
