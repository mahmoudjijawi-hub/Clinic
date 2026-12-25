"""مسلسلات REST API للباقات والاشتراكات."""
from rest_framework import serializers
from .models import Plan, Subscription, SubscriptionPayment


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = [
            "id",
            "name",
            "code",
            "description",
            "monthly_price",
            "yearly_price",
            "currency",
            "trial_days",
            "max_users",
            "max_doctors",
            "max_branches",
            "features",
        ]


class SubscriptionPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPayment
        fields = [
            "id",
            "amount",
            "currency",
            "payment_method",
            "reference_number",
            "paid_at",
            "is_approved",
            "notes",
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    allows_write_access = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            "id",
            "clinic",
            "plan",
            "billing_cycle",
            "status",
            "status_display",
            "start_date",
            "end_date",
            "grace_period_days",
            "allows_write_access",
        ]

    def get_allows_write_access(self, obj):
        return obj.allows_write_access()
