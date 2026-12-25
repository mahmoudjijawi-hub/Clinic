"""نماذج المخزون والموردين والمختبرات والأجهزة والتعقيم."""
from decimal import Decimal
from django.db import models
from django.utils import timezone
from apps.common.models import TenantBaseModel


class Supplier(TenantBaseModel):
    name = models.CharField(max_length=150, verbose_name="اسم المورد")
    phone = models.CharField(max_length=30, blank=True, default="", verbose_name="الهاتف")
    email = models.EmailField(blank=True, default="", verbose_name="البريد الإلكتروني")
    address = models.CharField(max_length=255, blank=True, default="", verbose_name="العنوان")
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), verbose_name="الرصيد المستحق")

    class Meta:
        verbose_name = "مورد"
        verbose_name_plural = "الموردون"


class InventoryItem(TenantBaseModel):
    name = models.CharField(max_length=150, verbose_name="اسم المادة")
    sku = models.CharField(max_length=50, blank=True, default="", verbose_name="رمز المادة")
    category = models.CharField(max_length=100, default="مواد طبية", verbose_name="التصنيف")
    quantity = models.IntegerField(default=0, verbose_name="الكمية الحالية")
    unit = models.CharField(max_length=30, default="قطعة", verbose_name="وحدة القياس")
    min_quantity = models.IntegerField(default=5, verbose_name="الحد الأدنى")
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), verbose_name="سعر الشراء")
    expiry_date = models.DateField(null=True, blank=True, verbose_name="تاريخ انتهاء الصلاحية")
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="المورد")

    @property
    def is_low_stock(self):
        return self.quantity <= self.min_quantity


class StockMovement(TenantBaseModel):
    TYPE_CHOICES = [("IN", "توريد / شراء"), ("OUT", "استهلاك"), ("ADJUST", "تعديل جرد")]
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="movements", verbose_name="المادة")
    movement_type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name="نوع الحركة")
    quantity = models.IntegerField(verbose_name="الكمية")
    notes = models.CharField(max_length=255, blank=True, default="", verbose_name="ملاحظات")


class LabOrder(TenantBaseModel):
    STATUS_CHOICES = [
        ("NEW", "جديد"),
        ("SENT", "تم الإرسال"),
        ("IN_PROGRESS", "قيد التنفيذ"),
        ("READY", "جاهز"),
        ("RECEIVED", "تم الاستلام"),
        ("CANCELLED", "ملغي"),
    ]
    lab_name = models.CharField(max_length=150, verbose_name="اسم المختبر")
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="lab_orders", verbose_name="المريض")
    tooth_number = models.CharField(max_length=30, blank=True, default="", verbose_name="السن")
    work_type = models.CharField(max_length=150, verbose_name="نوع العمل")
    shade = models.CharField(max_length=40, blank=True, default="", verbose_name="اللون المطلوب")
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), verbose_name="التكلفة")
    due_date = models.DateField(null=True, blank=True, verbose_name="تاريخ التسليم المتوقع")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="NEW", verbose_name="الحالة")

    @property
    def is_overdue(self):
        return bool(self.due_date and self.status not in {"RECEIVED", "CANCELLED"} and self.due_date < timezone.localdate())


class Equipment(TenantBaseModel):
    KIND_CHOICES = [("CHAIR", "كرسي أسنان"), ("DEVICE", "جهاز طبي")]
    STATUS_CHOICES = [("ACTIVE", "يعمل"), ("MAINTENANCE", "قيد الصيانة"), ("STOPPED", "متوقف")]
    name = models.CharField(max_length=150, verbose_name="الاسم")
    kind = models.CharField(max_length=15, choices=KIND_CHOICES, default="CHAIR", verbose_name="النوع")
    serial_number = models.CharField(max_length=80, blank=True, default="", verbose_name="الرقم التسلسلي")
    location = models.CharField(max_length=100, blank=True, default="", verbose_name="الموقع / الغرفة")
    next_maintenance = models.DateField(null=True, blank=True, verbose_name="موعد الصيانة القادمة")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ACTIVE", verbose_name="الحالة")


class SterilizationCycle(TenantBaseModel):
    cycle_number = models.CharField(max_length=50, verbose_name="رقم الدورة")
    device_name = models.CharField(max_length=150, verbose_name="جهاز التعقيم")
    indicator_result = models.CharField(max_length=50, default="ناجح (PASS)", verbose_name="نتيجة المؤشر")
    room_cleaned = models.BooleanField(default=True, verbose_name="تنظيف الغرفة")
    cycle_date = models.DateTimeField(default=timezone.now, verbose_name="التاريخ والوقت")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")
