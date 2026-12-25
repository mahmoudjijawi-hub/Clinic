"""نماذج الباقات والاشتراكات والمدفوعات وسجل التجديدات."""
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from apps.common.models import BaseModel


class BillingCycle(models.TextChoices):
    MONTHLY = "MONTHLY", "شهري"
    YEARLY = "YEARLY", "سنوي"


class SubscriptionStatus(models.TextChoices):
    TRIAL = "TRIAL", "فترة تجريبية"
    ACTIVE = "ACTIVE", "نشط"
    EXPIRING_SOON = "EXPIRING_SOON", "ينتهي قريباً"
    EXPIRED = "EXPIRED", "منتهي"
    SUSPENDED = "SUSPENDED", "معلق"
    CANCELLED = "CANCELLED", "ملغي"


class Plan(BaseModel):
    """باقات الاشتراك القابلة للتعديل من لوحة صاحب المنصة دون تعديل الكود."""

    name = models.CharField(max_length=100, unique=True, verbose_name="اسم الباقة")
    code = models.SlugField(max_length=50, unique=True, verbose_name="رمز الباقة")
    description = models.TextField(blank=True, default="", verbose_name="وصف الباقة")
    monthly_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        verbose_name="السعر الشهري",
    )
    yearly_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        verbose_name="السعر السنوي",
    )
    currency = models.CharField(max_length=10, default="USD", verbose_name="العملة")
    trial_days = models.PositiveIntegerField(default=14, verbose_name="أيام الفترة التجريبية")
    max_users = models.PositiveIntegerField(default=3, verbose_name="الحد الأقصى للمستخدمين")
    max_doctors = models.PositiveIntegerField(default=1, verbose_name="الحد الأقصى للأطباء")
    max_branches = models.PositiveIntegerField(default=1, verbose_name="الحد الأقصى للفروع")
    features = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="الميزات المفعّلة",
        help_text='مثال: {"odontogram": true, "inventory": true, "advanced_reports": false}',
    )
    sort_order = models.PositiveIntegerField(default=0, verbose_name="ترتيب العرض")

    class Meta:
        verbose_name = "باقة اشتراك"
        verbose_name_plural = "باقات الاشتراك"
        ordering = ["sort_order", "monthly_price"]

    def __str__(self):
        return self.name

    def has_feature(self, feature_key: str) -> bool:
        return bool(self.features.get(feature_key, False))


class Subscription(BaseModel):
    """اشتراك عيادة محددة في إحدى باقات المنصة."""

    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.PROTECT,
        related_name="subscriptions",
        verbose_name="العيادة",
    )
    plan = models.ForeignKey(
        Plan,
        on_delete=models.PROTECT,
        related_name="subscriptions",
        verbose_name="الباقة",
    )
    billing_cycle = models.CharField(
        max_length=20,
        choices=BillingCycle.choices,
        default=BillingCycle.MONTHLY,
        verbose_name="دورة الفوترة",
    )
    status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.TRIAL,
        db_index=True,
        verbose_name="حالة الاشتراك",
    )
    start_date = models.DateField(default=timezone.localdate, verbose_name="تاريخ البداية")
    end_date = models.DateField(verbose_name="تاريخ الانتهاء")
    grace_period_days = models.PositiveIntegerField(default=0, verbose_name="أيام فترة السماح")
    auto_renew = models.BooleanField(default=False, verbose_name="تجديد تلقائي")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "اشتراك"
        verbose_name_plural = "الاشتراكات"
        ordering = ["-start_date", "-created_at"]
        indexes = [
            models.Index(fields=["clinic", "status"]),
            models.Index(fields=["end_date"]),
        ]

    def __str__(self):
        return f"{self.clinic.clinic_name} - {self.plan.name} ({self.get_status_display()})"

    @property
    def effective_end_date(self):
        """تاريخ الانتهاء الفعلي شاملاً فترة السماح الاختيارية."""
        return self.end_date + timezone.timedelta(days=self.grace_period_days)

    def allows_write_access(self) -> bool:
        """
        يحدد ما إذا كان مسموحاً للعيادة تنفيذ العمليات التجارية الجديدة.
        حتى بعد الانتهاء تبقى البيانات الطبية محفوظة وقابلة للقراءة/التصدير وفق الصلاحيات.
        """
        if self.status in {SubscriptionStatus.SUSPENDED, SubscriptionStatus.CANCELLED, SubscriptionStatus.EXPIRED}:
            return False
        today = timezone.localdate()
        return today <= self.effective_end_date


class SubscriptionPayment(BaseModel):
    """سجل دفعات وتجديدات اشتراكات العيادات."""

    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name="الاشتراك",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        verbose_name="المبلغ",
    )
    currency = models.CharField(max_length=10, default="USD", verbose_name="العملة")
    payment_method = models.CharField(max_length=50, verbose_name="طريقة الدفع")
    reference_number = models.CharField(max_length=120, blank=True, default="", verbose_name="رقم عملية الدفع")
    paid_at = models.DateTimeField(default=timezone.now, verbose_name="تاريخ الدفع")
    is_approved = models.BooleanField(default=True, verbose_name="دفعة معتمدة")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "دفعة اشتراك"
        verbose_name_plural = "دفعات الاشتراكات"
        ordering = ["-paid_at"]

    def __str__(self):
        return f"{self.subscription.clinic.clinic_name} - {self.amount} {self.currency}"
