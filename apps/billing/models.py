"""نماذج الخدمات والفواتير والمدفوعات والمصاريف باستخدام DecimalField فقط."""
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.utils import timezone
from apps.common.models import TenantBaseModel


class ServiceItem(TenantBaseModel):
    name = models.CharField(max_length=150, verbose_name="اسم الخدمة")
    code = models.CharField(max_length=30, blank=True, default="", verbose_name="رمز الخدمة")
    category = models.CharField(max_length=100, blank=True, default="عام", verbose_name="التصنيف")
    price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))], verbose_name="السعر")
    duration_minutes = models.PositiveIntegerField(default=30, verbose_name="المدة (دقيقة)")

    class Meta:
        verbose_name = "خدمة"
        verbose_name_plural = "الخدمات والأسعار"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.price})"


class InvoiceStatus(models.TextChoices):
    DRAFT = "DRAFT", "مسودة"
    UNPAID = "UNPAID", "غير مدفوعة"
    PARTIALLY_PAID = "PARTIALLY_PAID", "مدفوعة جزئياً"
    PAID = "PAID", "مدفوعة"
    CANCELLED = "CANCELLED", "ملغاة"


class Invoice(TenantBaseModel):
    invoice_number = models.CharField(max_length=30, verbose_name="رقم الفاتورة")
    patient = models.ForeignKey("patients.Patient", on_delete=models.PROTECT, related_name="invoices", verbose_name="المريض")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="الطبيب")
    issue_date = models.DateField(default=timezone.localdate, verbose_name="تاريخ الإصدار")
    description = models.CharField(max_length=255, default="خدمات علاجية", verbose_name="الوصف / الخدمات")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))], verbose_name="المجموع الفرعي")
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))], verbose_name="الخصم")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), verbose_name="الإجمالي")
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), verbose_name="المدفوع")
    status = models.CharField(max_length=20, choices=InvoiceStatus.choices, default=InvoiceStatus.UNPAID, verbose_name="الحالة")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "فاتورة"
        verbose_name_plural = "الفواتير"
        ordering = ["-issue_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["clinic", "invoice_number"], name="unique_invoice_number_per_clinic"),
        ]

    @property
    def remaining_amount(self):
        return max(Decimal("0.00"), self.total_amount - self.paid_amount)

    def recalculate_totals(self):
        self.total_amount = max(Decimal("0.00"), Decimal(self.subtotal) - Decimal(self.discount))
        paid = self.payments.aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        self.paid_amount = paid
        if self.status != InvoiceStatus.CANCELLED:
            if self.paid_amount >= self.total_amount and self.total_amount > 0:
                self.status = InvoiceStatus.PAID
            elif self.paid_amount > 0:
                self.status = InvoiceStatus.PARTIALLY_PAID
            else:
                self.status = InvoiceStatus.UNPAID

    def save(self, *args, **kwargs):
        if not self.invoice_number and self.clinic_id:
            prefix = "INV"
            if hasattr(self.clinic, "settings") and self.clinic.settings.invoice_prefix:
                prefix = self.clinic.settings.invoice_prefix
            count = Invoice.all_objects.filter(clinic_id=self.clinic_id).count() + 1
            candidate = f"{prefix}-{count:04d}"
            while Invoice.all_objects.filter(clinic_id=self.clinic_id, invoice_number=candidate).exists():
                count += 1
                candidate = f"{prefix}-{count:04d}"
            self.invoice_number = candidate
        self.total_amount = max(Decimal("0.00"), Decimal(self.subtotal) - Decimal(self.discount))
        super().save(*args, **kwargs)


class Payment(TenantBaseModel):
    METHOD_CHOICES = [
        ("CASH", "نقدي"),
        ("BANK", "تحويل بنكي"),
        ("CARD", "دفع إلكتروني"),
        ("INSTALLMENT", "أقساط"),
    ]
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments", verbose_name="الفاتورة")
    patient = models.ForeignKey("patients.Patient", on_delete=models.PROTECT, related_name="payments", verbose_name="المريض")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))], verbose_name="المبلغ")
    payment_method = models.CharField(max_length=20, choices=METHOD_CHOICES, default="CASH", verbose_name="طريقة الدفع")
    payment_date = models.DateField(default=timezone.localdate, verbose_name="تاريخ الدفع")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "دفعة"
        verbose_name_plural = "المدفوعات"
        ordering = ["-payment_date", "-created_at"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.invoice.recalculate_totals()
        self.invoice.save(update_fields=["paid_amount", "status", "total_amount", "updated_at"])


class Expense(TenantBaseModel):
    CATEGORY_CHOICES = [
        ("RENT", "إيجار"),
        ("SALARIES", "رواتب"),
        ("UTILITIES", "كهرباء وماء وإنترنت"),
        ("MATERIALS", "مواد طبية"),
        ("LAB", "مختبرات"),
        ("MAINTENANCE", "صيانة أجهزة"),
        ("MARKETING", "تسويق"),
        ("OTHER", "مصاريف أخرى"),
    ]
    category = models.CharField(max_length=25, choices=CATEGORY_CHOICES, default="OTHER", verbose_name="التصنيف")
    title = models.CharField(max_length=200, verbose_name="البيان")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))], verbose_name="المبلغ")
    expense_date = models.DateField(default=timezone.localdate, verbose_name="التاريخ")
    payment_method = models.CharField(max_length=50, default="نقدي", verbose_name="طريقة الدفع")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "مصروف"
        verbose_name_plural = "المصاريف"
        ordering = ["-expense_date", "-created_at"]
