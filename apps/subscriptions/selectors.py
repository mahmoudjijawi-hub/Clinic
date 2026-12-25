"""استعلامات القراءة الخاصة بالاشتراكات."""
from datetime import timedelta
from django.utils import timezone
from .models import Subscription, SubscriptionStatus


def get_expiring_soon_subscriptions(days: int = 7):
    """إرجاع الاشتراكات التي ستنتهي خلال عدد أيام محدد."""
    today = timezone.localdate()
    threshold = today + timedelta(days=days)
    return Subscription.objects.select_related("clinic", "plan").filter(
        status__in=[SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL, SubscriptionStatus.EXPIRING_SOON],
        end_date__gte=today,
        end_date__lte=threshold,
    )
