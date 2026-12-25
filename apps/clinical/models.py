"""نماذج الأشعة والصور الطبية الخاصة والوصفات الطبية."""
from django.db import models
from apps.common.models import TenantBaseModel
from apps.common.validators import validate_medical_file


class MedicalAttachment(TenantBaseModel):
    CATEGORY_CHOICES = [
        ("XRAY", "أشعة سينية / بانوراما"),
        ("BEFORE", "صورة قبل العلاج"),
        ("AFTER", "صورة بعد العلاج"),
        ("REPORT", "تقرير طبي"),
        ("OTHER", "أخرى"),
    ]
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="attachments", verbose_name="المريض")
    title = models.CharField(max_length=200, verbose_name="عنوان الملف")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="XRAY", verbose_name="التصنيف")
    tooth_number = models.CharField(max_length=15, blank=True, default="", verbose_name="رقم السن")
    file = models.FileField(upload_to="medical_files/%Y/%m/", validators=[validate_medical_file], verbose_name="الملف الطبي")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "ملف طبي / أشعة"
        verbose_name_plural = "الأشعة والصور الطبية"
        ordering = ["-created_at"]


class Prescription(TenantBaseModel):
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="prescriptions", verbose_name="المريض")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="الطبيب")
    diagnosis = models.CharField(max_length=255, blank=True, default="", verbose_name="التشخيص")
    medications_text = models.TextField(verbose_name="الأدوية والجرعات والتعليمات (يدخلها الطبيب يدوياً)")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات إضافية")
    is_approved = models.BooleanField(default=True, verbose_name="معتمدة")

    class Meta:
        verbose_name = "وصفة طبية"
        verbose_name_plural = "الوصفات الطبية"
        ordering = ["-created_at"]
