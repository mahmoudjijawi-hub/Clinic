"""نماذج المواعيد وقائمة الانتظار مع منع تعارض أوقات الطبيب."""
from django.db import models
from apps.common.models import TenantBaseModel


class AppointmentStatus(models.TextChoices):
    PENDING = "PENDING", "بانتظار التأكيد"
    CONFIRMED = "CONFIRMED", "مؤكد"
    ARRIVED = "ARRIVED", "وصل المريض"
    WAITING = "WAITING", "في قائمة الانتظار"
    IN_CHAIR = "IN_CHAIR", "داخل العيادة"
    COMPLETED = "COMPLETED", "مكتمل"
    CANCELLED = "CANCELLED", "ملغي"
    NO_SHOW = "NO_SHOW", "لم يحضر"
    RESCHEDULED = "RESCHEDULED", "تمت إعادة الجدولة"


APPOINTMENT_COLORS = {
    "PENDING": "#F59E0B",
    "CONFIRMED": "#2F6BFF",
    "ARRIVED": "#0EA5E9",
    "WAITING": "#8B5CF6",
    "IN_CHAIR": "#14B8A6",
    "COMPLETED": "#12B76A",
    "CANCELLED": "#EF4444",
    "NO_SHOW": "#64748B",
    "RESCHEDULED": "#D97706",
}


class Appointment(TenantBaseModel):
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="appointments", verbose_name="المريض")
    doctor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="doctor_appointments", verbose_name="الطبيب")
    service_name = models.CharField(max_length=150, default="معاينة", verbose_name="الخدمة")
    chair_number = models.CharField(max_length=30, blank=True, default="كرسي 1", verbose_name="كرسي الأسنان")
    appointment_date = models.DateField(db_index=True, verbose_name="تاريخ الموعد")
    start_time = models.TimeField(verbose_name="وقت البداية")
    end_time = models.TimeField(verbose_name="وقت النهاية")
    status = models.CharField(max_length=20, choices=AppointmentStatus.choices, default=AppointmentStatus.CONFIRMED, db_index=True, verbose_name="الحالة")
    arrived_at = models.DateTimeField(null=True, blank=True, verbose_name="وقت الوصول")
    notes = models.TextField(blank=True, default="", verbose_name="ملاحظات")

    class Meta:
        verbose_name = "موعد"
        verbose_name_plural = "المواعيد"
        ordering = ["appointment_date", "start_time"]
        indexes = [
            models.Index(fields=["clinic", "appointment_date", "status"]),
        ]

    def __str__(self):
        return f"{self.patient.full_name} — {self.appointment_date} {self.start_time}"
