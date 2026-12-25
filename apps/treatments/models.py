"""نماذج خطط العلاج والبنود الإجرائية والزيارات/الجلسات السريرية."""
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from apps.common.models import TenantBaseModel


class PlanStatus(models.TextChoices):
    DRAFT = "DRAFT", "مسودة"
    PENDING_APPROVAL = "PENDING_APPROVAL", "بانتظار موافقة المريض"
    ACCEPTED = "ACCEPTED", "مقبولة"
    IN_PROGRESS = "IN_PROGRESS", "قيد التنفيذ"
    COMPLETED = "COMPLETED", "مكتملة"
    PAUSED = "PAUSED", "متوقفة"
    CANCELLED = "CANCELLED", "ملغاة"


class TreatmentPlan(TenantBaseModel):
    plan_number = models.CharField(max_length=30, verbose_name="رقم الخطة")
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="treatment_plans", verbose_name="المريض")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="الطبيب")
    title = models.CharField(max_length=200, verbose_name="عنوان الخطة")
    diagnosis = models.TextField(blank=True, default="", verbose_name="التشخيص")
    tooth_numbers = models.CharField(max_length=120, blank=True, default="", verbose_name="الأسنان المعنية")
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))], verbose_name="التكلفة التقديرية")
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))], verbose_name="الخصم")
    total_sessions = models.PositiveIntegerField(default=1, verbose_name="عدد الجلسات")
    completed_sessions = models.PositiveIntegerField(default=0, verbose_name="الجلسات المكتملة")
    status = models.CharField(max_length=25, choices=PlanStatus.choices, default=PlanStatus.DRAFT, verbose_name="الحالة")
    patient_approved = models.BooleanField(default=False, verbose_name="موافقة المريض")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "خطة علاج"
        verbose_name_plural = "خطط العلاج"
        ordering = ["-created_at"]

    @property
    def final_cost(self):
        return max(Decimal("0.00"), self.estimated_cost - self.discount)

    @property
    def progress_pct(self):
        if not self.total_sessions:
            return 0
        return min(100, int((self.completed_sessions / self.total_sessions) * 100))

    def save(self, *args, **kwargs):
        if not self.plan_number and self.clinic_id:
            count = TreatmentPlan.all_objects.filter(clinic_id=self.clinic_id).count() + 1
            self.plan_number = f"TP-{count:04d}"
        super().save(*args, **kwargs)


class Visit(TenantBaseModel):
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="visits", verbose_name="المريض")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="الطبيب")
    treatment_plan = models.ForeignKey(TreatmentPlan, on_delete=models.SET_NULL, null=True, blank=True, related_name="visits", verbose_name="خطة العلاج")
    visit_date = models.DateTimeField(default=timezone.now, verbose_name="تاريخ ووقت الزيارة")
    reason = models.CharField(max_length=200, verbose_name="سبب الزيارة")
    chief_complaint = models.TextField(blank=True, default="", verbose_name="الشكوى الرئيسية")
    examination = models.TextField(blank=True, default="", verbose_name="الفحص")
    diagnosis = models.TextField(blank=True, default="", verbose_name="التشخيص")
    procedures = models.TextField(blank=True, default="", verbose_name="الإجراءات المنفذة")
    teeth_involved = models.CharField(max_length=120, blank=True, default="", verbose_name="الأسنان المعنية")
    materials_used = models.TextField(blank=True, default="", verbose_name="المواد المستخدمة")
    post_op_instructions = models.TextField(blank=True, default="", verbose_name="تعليمات ما بعد العلاج")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات الطبيب")

    class Meta:
        verbose_name = "زيارة / جلسة"
        verbose_name_plural = "الزيارات والجلسات"
        ordering = ["-visit_date"]
