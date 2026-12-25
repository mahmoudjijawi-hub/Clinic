"""نماذج العيادات (Multi-Tenant Root) وإعدادات كل عيادة."""
from django.conf import settings
from django.db import models
from django.utils.text import slugify
from apps.common.models import BaseModel
from apps.common.validators import validate_image_file, validate_phone_number


class ClinicStatus(models.TextChoices):
    """حالات العيادة في المنصة."""

    ACTIVE = "ACTIVE", "نشطة"
    SUSPENDED = "SUSPENDED", "معلقة"
    ARCHIVED = "ARCHIVED", "مؤرشفة"


class Clinic(BaseModel):
    """
    الكيان الرئيسي لكل عيادة مشتركة في نظام SaaS.
    جميع بيانات المرضى والمواعيد والفواتير ترتبط به لعزل كامل للبيانات.
    """

    clinic_name = models.CharField(max_length=200, verbose_name="اسم العيادة")
    clinic_slug = models.SlugField(
        max_length=220,
        unique=True,
        allow_unicode=False,
        verbose_name="الرابط المختصر",
    )
    logo = models.ImageField(
        upload_to="clinics/logos/%Y/%m/",
        null=True,
        blank=True,
        validators=[validate_image_file],
        verbose_name="شعار العيادة",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="owned_clinics",
        verbose_name="صاحب العيادة",
    )
    phone = models.CharField(
        max_length=25,
        validators=[validate_phone_number],
        verbose_name="رقم الهاتف",
    )
    whatsapp = models.CharField(
        max_length=25,
        blank=True,
        default="",
        validators=[validate_phone_number],
        verbose_name="رقم واتساب",
    )
    email = models.EmailField(verbose_name="البريد الإلكتروني")
    address = models.TextField(blank=True, default="", verbose_name="العنوان")
    country = models.CharField(max_length=100, default="سوريا", verbose_name="الدولة")
    city = models.CharField(max_length=100, blank=True, default="", verbose_name="المدينة")
    currency = models.CharField(max_length=10, default="USD", verbose_name="العملة")
    timezone = models.CharField(max_length=64, default="Asia/Damascus", verbose_name="المنطقة الزمنية")
    language = models.CharField(
        max_length=5,
        choices=[("ar", "العربية"), ("en", "English")],
        default="ar",
        verbose_name="اللغة الافتراضية",
    )
    status = models.CharField(
        max_length=20,
        choices=ClinicStatus.choices,
        default=ClinicStatus.ACTIVE,
        db_index=True,
        verbose_name="حالة العيادة",
    )

    class Meta:
        verbose_name = "عيادة"
        verbose_name_plural = "العيادات"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["clinic_slug"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return self.clinic_name

    def save(self, *args, **kwargs):
        if not self.clinic_slug:
            base_slug = slugify(self.clinic_name) or "clinic"
            slug = base_slug
            counter = 1
            while Clinic.all_objects.filter(clinic_slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.clinic_slug = slug
        super().save(*args, **kwargs)

    @property
    def current_subscription(self):
        """إرجاع أحدث اشتراك للعيادة."""
        return self.subscriptions.order_by("-start_date", "-created_at").first()


class ClinicSettings(BaseModel):
    """الإعدادات التفصيلية القابلة للتخصيص لكل عيادة."""

    clinic = models.OneToOneField(
        Clinic,
        on_delete=models.CASCADE,
        related_name="settings",
        verbose_name="العيادة",
    )
    default_appointment_duration = models.PositiveIntegerField(
        default=30,
        verbose_name="مدة الموعد الافتراضية (دقيقة)",
    )
    working_days = models.JSONField(
        default=list,
        blank=True,
        verbose_name="أيام العمل",
    )
    working_hours_start = models.TimeField(default="09:00", verbose_name="بداية الدوام")
    working_hours_end = models.TimeField(default="18:00", verbose_name="نهاية الدوام")
    online_booking_enabled = models.BooleanField(default=True, verbose_name="تفعيل الحجز الإلكتروني")
    patient_portal_enabled = models.BooleanField(default=False, verbose_name="تفعيل بوابة المريض")
    primary_color = models.CharField(max_length=20, blank=True, default="", verbose_name="اللون الأساسي")
    secondary_color = models.CharField(max_length=20, blank=True, default="", verbose_name="اللون الثانوي")
    invoice_prefix = models.CharField(max_length=10, default="INV", verbose_name="بادئة الفواتير")
    patient_prefix = models.CharField(max_length=10, default="PT", verbose_name="بادئة أرقام المرضى")

    class Meta:
        verbose_name = "إعدادات العيادة"
        verbose_name_plural = "إعدادات العيادات"

    def __str__(self):
        return f"إعدادات {self.clinic.clinic_name}"
