"""منطق الأعمال الخاص بالاشتراكات والتحقق من حدود الباقات."""
from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from .models import BillingCycle, Plan, Subscription, SubscriptionPayment, SubscriptionStatus


def create_trial_subscription(*, clinic, plan: Plan, trial_days: int | None = None, created_by=None) -> Subscription:
    """إنشاء اشتراك تجريبي لعيادة جديدة."""
    days = trial_days if trial_days is not None else plan.trial_days
    today = timezone.localdate()
    return Subscription.objects.create(
        clinic=clinic,
        plan=plan,
        billing_cycle=BillingCycle.MONTHLY,
        status=SubscriptionStatus.TRIAL,
        start_date=today,
        end_date=today + timedelta(days=days),
        created_by=created_by,
    )


@transaction.atomic
def renew_subscription(
    *,
    subscription: Subscription,
    billing_cycle: str,
    amount,
    payment_method: str,
    reference_number: str = "",
    approved_by=None,
) -> Subscription:
    """تسجيل دفعة تجديد معتمدة وتفعيل الاشتراك وتمديد تاريخ الانتهاء تلقائياً."""
    days_to_add = 365 if billing_cycle == BillingCycle.YEARLY else 30
    base_date = max(subscription.end_date, timezone.localdate())

    SubscriptionPayment.objects.create(
        subscription=subscription,
        amount=amount,
        currency=subscription.plan.currency,
        payment_method=payment_method,
        reference_number=reference_number,
        is_approved=True,
        created_by=approved_by,
    )

    subscription.billing_cycle = billing_cycle
    subscription.end_date = base_date + timedelta(days=days_to_add)
    subscription.status = SubscriptionStatus.ACTIVE
    subscription.updated_by = approved_by
    subscription.save(update_fields=["billing_cycle", "end_date", "status", "updated_by", "updated_at"])
    return subscription


def check_clinic_feature(clinic, feature_key: str) -> bool:
    """التحقق من توفر ميزة محددة ضمن باقة العيادة الحالية من جهة Backend."""
    subscription = clinic.current_subscription
    if not subscription:
        return False
    return subscription.plan.has_feature(feature_key)
