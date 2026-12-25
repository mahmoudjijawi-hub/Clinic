"""نماذج خريطة الأسنان التفاعلية (FDI) مع الاحتفاظ بالتاريخ الكامل لكل سن."""
from django.db import models
from apps.common.models import TenantBaseModel


class ToothStatus(models.TextChoices):
    HEALTHY = "HEALTHY", "سليم"
    CARIES = "CARIES", "تسوس"
    FILLING = "FILLING", "حشوة"
    COMPOSITE = "COMPOSITE", "حشوة تجميلية"
    ROOT_CANAL = "ROOT_CANAL", "علاج عصب"
    MISSING = "MISSING", "سن مفقود"
    EXTRACTED = "EXTRACTED", "سن مخلوع"
    FRACTURED = "FRACTURED", "سن مكسور"
    CROWN = "CROWN", "تاج"
    BRIDGE = "BRIDGE", "جسر"
    IMPLANT = "IMPLANT", "زرعة"
    VENEER = "VENEER", "قشرة تجميلية"
    GUM_TREATMENT = "GUM_TREATMENT", "علاج لثة"
    PLANNED = "PLANNED", "علاج مقترح"
    IN_PROGRESS = "IN_PROGRESS", "علاج قيد التنفيذ"
    COMPLETED = "COMPLETED", "علاج مكتمل"


TOOTH_STATUS_COLORS = {
    "HEALTHY": "#E2E8F0",
    "CARIES": "#EF4444",
    "FILLING": "#3B82F6",
    "COMPOSITE": "#0EA5E9",
    "ROOT_CANAL": "#8B5CF6",
    "MISSING": "#64748B",
    "EXTRACTED": "#475569",
    "FRACTURED": "#F97316",
    "CROWN": "#EAB308",
    "BRIDGE": "#D97706",
    "IMPLANT": "#14B8A6",
    "VENEER": "#EC4899",
    "GUM_TREATMENT": "#F43F5E",
    "PLANNED": "#6366F1",
    "IN_PROGRESS": "#F59E0B",
    "COMPLETED": "#10B981",
}


class ToothRecord(TenantBaseModel):
    """الحالة الحالية للسن (وفق نظام FDI)."""

    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="tooth_records", verbose_name="المريض")
    tooth_number = models.CharField(max_length=5, verbose_name="رقم السن (FDI)")
    dentition_type = models.CharField(
        max_length=15,
        choices=[("PERMANENT", "دائم"), ("PRIMARY", "لبني")],
        default="PERMANENT",
        verbose_name="نوع الأسنان",
    )
    status = models.CharField(max_length=25, choices=ToothStatus.choices, default=ToothStatus.HEALTHY, verbose_name="الحالة")
    surfaces = models.CharField(max_length=120, blank=True, default="", verbose_name="الأسطح المعنية")
    diagnosis = models.TextField(blank=True, default="", verbose_name="التشخيص")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات الطبيب")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="الطبيب المعالج")

    class Meta:
        verbose_name = "سجل سن"
        verbose_name_plural = "سجلات الأسنان"
        constraints = [
            models.UniqueConstraint(fields=["patient", "tooth_number"], name="unique_patient_tooth_fdi"),
        ]


class ToothHistoryLog(TenantBaseModel):
    """سجل تاريخي غير قابل للفقد لكل تغيير يطرأ على حالة السن."""

    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="tooth_history", verbose_name="المريض")
    tooth_number = models.CharField(max_length=5, verbose_name="رقم السن")
    previous_status = models.CharField(max_length=25, blank=True, default="", verbose_name="الحالة السابقة")
    new_status = models.CharField(max_length=25, choices=ToothStatus.choices, verbose_name="الحالة الجديدة")
    surfaces = models.CharField(max_length=120, blank=True, default="", verbose_name="الأسطح")
    diagnosis = models.TextField(blank=True, default="", verbose_name="التشخيص")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="الطبيب")

    class Meta:
        verbose_name = "سجل تاريخ سن"
        verbose_name_plural = "تاريخ الأسنان"
        ordering = ["-created_at"]
