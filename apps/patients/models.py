"""نماذج المرضى والتاريخ الطبي مع رقم تسلسلي فريد داخل كل عيادة."""
from datetime import date
from django.db import models
from apps.common.models import TenantBaseModel
from apps.common.validators import validate_phone_number


class GenderChoices(models.TextChoices):
    MALE = "MALE", "ذكر"
    FEMALE = "FEMALE", "أنثى"


class PatientStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "نشط"
    ARCHIVED = "ARCHIVED", "مؤرشف"


class Patient(TenantBaseModel):
    """بيانات المريض الأساسية (معزولة لكل عيادة)."""

    patient_number = models.CharField(max_length=30, verbose_name="رقم المريض")
    first_name = models.CharField(max_length=100, verbose_name="الاسم الأول")
    father_name = models.CharField(max_length=100, blank=True, default="", verbose_name="اسم الأب")
    last_name = models.CharField(max_length=100, verbose_name="اسم العائلة")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="تاريخ الميلاد")
    gender = models.CharField(max_length=10, choices=GenderChoices.choices, default=GenderChoices.MALE, verbose_name="الجنس")
    phone = models.CharField(max_length=25, validators=[validate_phone_number], verbose_name="رقم الهاتف")
    whatsapp = models.CharField(max_length=25, blank=True, default="", verbose_name="رقم واتساب")
    email = models.EmailField(blank=True, default="", verbose_name="البريد الإلكتروني")
    address = models.CharField(max_length=255, blank=True, default="", verbose_name="العنوان")
    city = models.CharField(max_length=100, blank=True, default="", verbose_name="المدينة")
    guardian_name = models.CharField(max_length=150, blank=True, default="", verbose_name="اسم ولي الأمر")
    guardian_phone = models.CharField(max_length=25, blank=True, default="", verbose_name="هاتف ولي الأمر")
    emergency_phone = models.CharField(max_length=25, blank=True, default="", verbose_name="رقم الطوارئ")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات إدارية")
    status = models.CharField(max_length=20, choices=PatientStatus.choices, default=PatientStatus.ACTIVE, verbose_name="الحالة")

    class Meta:
        verbose_name = "مريض"
        verbose_name_plural = "المرضى"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["clinic", "patient_number"], name="unique_patient_number_per_clinic"),
        ]
        indexes = [
            models.Index(fields=["clinic", "phone"]),
            models.Index(fields=["clinic", "patient_number"]),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.patient_number})"

    @property
    def full_name(self):
        parts = [self.first_name, self.father_name, self.last_name]
        return " ".join(p for p in parts if p).strip()

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    def save(self, *args, **kwargs):
        if not self.patient_number and self.clinic_id:
            prefix = "PT"
            if hasattr(self.clinic, "settings") and self.clinic.settings.patient_prefix:
                prefix = self.clinic.settings.patient_prefix
            count = Patient.all_objects.filter(clinic_id=self.clinic_id).count() + 1
            candidate = f"{prefix}-{count:04d}"
            while Patient.all_objects.filter(clinic_id=self.clinic_id, patient_number=candidate).exists():
                count += 1
                candidate = f"{prefix}-{count:04d}"
            self.patient_number = candidate
        super().save(*args, **kwargs)


class MedicalHistory(TenantBaseModel):
    """التاريخ الطبي والتنبيهات السريرية لكل مريض."""

    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name="medical_history", verbose_name="المريض")
    has_diabetes = models.BooleanField(default=False, verbose_name="السكري")
    has_hypertension = models.BooleanField(default=False, verbose_name="ارتفاع ضغط الدم")
    has_heart_disease = models.BooleanField(default=False, verbose_name="أمراض القلب")
    has_asthma = models.BooleanField(default=False, verbose_name="الربو")
    has_liver_disease = models.BooleanField(default=False, verbose_name="أمراض الكبد")
    has_kidney_disease = models.BooleanField(default=False, verbose_name="أمراض الكلى")
    has_bleeding_disorder = models.BooleanField(default=False, verbose_name="اضطرابات النزيف")
    is_pregnant = models.BooleanField(default=False, verbose_name="حمل")
    is_smoker = models.BooleanField(default=False, verbose_name="مدخّن")
    drug_allergies = models.TextField(blank=True, default="", verbose_name="الحساسية الدوائية")
    current_medications = models.TextField(blank=True, default="", verbose_name="الأدوية الحالية")
    chronic_diseases = models.TextField(blank=True, default="", verbose_name="أمراض مزمنة أخرى")
    past_surgeries = models.TextField(blank=True, default="", verbose_name="عمليات جراحية سابقة")
    infectious_diseases = models.TextField(blank=True, default="", verbose_name="أمراض معدية ذات صلة")
    doctor_notes = models.TextField(blank=True, default="", verbose_name="ملاحظات الطبيب")

    class Meta:
        verbose_name = "تاريخ طبي"
        verbose_name_plural = "السجلات الطبية"

    def __str__(self):
        return f"التاريخ الطبي - {self.patient.full_name}"

    @property
    def active_alerts(self):
        """إرجاع قائمة التنبيهات الطبية البارزة للطبيب."""
        alerts = []
        if self.drug_allergies.strip():
            alerts.append(("danger", f"حساسية دوائية: {self.drug_allergies}"))
        if self.has_bleeding_disorder:
            alerts.append(("danger", "اضطراب نزيف"))
        if self.has_heart_disease:
            alerts.append(("warning", "أمراض قلب"))
        if self.has_diabetes:
            alerts.append(("warning", "مريض سكري"))
        if self.has_hypertension:
            alerts.append(("warning", "ارتفاع ضغط دم"))
        if self.has_asthma:
            alerts.append(("warning", "ربو"))
        if self.has_liver_disease or self.has_kidney_disease:
            alerts.append(("warning", "أمراض كبد / كلى"))
        if self.is_pregnant:
            alerts.append(("info", "حالة حمل"))
        if self.current_medications.strip():
            alerts.append(("info", f"أدوية حالية: {self.current_medications}"))
        return alerts
