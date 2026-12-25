"""نماذج المستخدمين والأدوار والصلاحيات القابلة للتخصيص لكل عيادة."""
import uuid
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from apps.common.models import BaseModel
from apps.common.validators import validate_image_file, validate_phone_number
from .managers import CustomUserManager


class UserRole(models.TextChoices):
    """الأدوار المعتمدة داخل منصة إدارة عيادات الأسنان."""

    SUPER_ADMIN = "SUPER_ADMIN", "مدير المنصة"
    CLINIC_OWNER = "CLINIC_OWNER", "صاحب العيادة"
    CLINIC_MANAGER = "CLINIC_MANAGER", "مدير العيادة"
    DENTIST = "DENTIST", "طبيب أسنان"
    RECEPTIONIST = "RECEPTIONIST", "موظف استقبال"
    ACCOUNTANT = "ACCOUNTANT", "محاسب"
    DENTAL_ASSISTANT = "DENTAL_ASSISTANT", "مساعد طبيب أسنان"
    INVENTORY_MANAGER = "INVENTORY_MANAGER", "مسؤول المخزون"


class User(AbstractBaseUser, PermissionsMixin):
    """
    نموذج المستخدم المخصص بمفتاح أساسي UUID.
    يرتبط المستخدم بعيادة واحدة (باستثناء Super Admin).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, verbose_name="المعرف")
    email = models.EmailField(unique=True, db_index=True, verbose_name="البريد الإلكتروني")
    first_name = models.CharField(max_length=100, verbose_name="الاسم الأول")
    last_name = models.CharField(max_length=100, verbose_name="اسم العائلة")
    phone = models.CharField(
        max_length=25,
        blank=True,
        default="",
        validators=[validate_phone_number],
        verbose_name="رقم الهاتف",
    )
    avatar = models.ImageField(
        upload_to="users/avatars/%Y/%m/",
        null=True,
        blank=True,
        validators=[validate_image_file],
        verbose_name="الصورة الشخصية",
    )
    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="users",
        verbose_name="العيادة",
    )
    role = models.CharField(
        max_length=30,
        choices=UserRole.choices,
        default=UserRole.RECEPTIONIST,
        db_index=True,
        verbose_name="الدور الوظيفي",
    )
    is_active = models.BooleanField(default=True, verbose_name="نشط")
    is_staff = models.BooleanField(default=False, verbose_name="دخول لوحة الإدارة")
    is_deleted = models.BooleanField(default=False, verbose_name="محذوف")
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name="تاريخ الحذف")
    two_factor_enabled = models.BooleanField(default=False, verbose_name="تفعيل المصادقة الثنائية")
    date_joined = models.DateTimeField(default=timezone.now, verbose_name="تاريخ الانضمام")
    created_by = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_users",
        verbose_name="أنشئ بواسطة",
    )

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "مستخدم"
        verbose_name_plural = "المستخدمون"
        ordering = ["-date_joined"]
        indexes = [
            models.Index(fields=["clinic", "role"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_super_admin(self):
        return self.is_superuser or self.role == UserRole.SUPER_ADMIN


class ClinicRolePermission(BaseModel):
    """
    تخصيص الصلاحيات لكل دور داخل كل عيادة على حدة
    (يسمح لصاحب العيادة بمنح أو منع صلاحيات محددة لكل دور).
    """

    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.CASCADE,
        related_name="role_permissions",
        verbose_name="العيادة",
    )
    role = models.CharField(max_length=30, choices=UserRole.choices, verbose_name="الدور الوظيفي")
    permission_code = models.CharField(max_length=100, verbose_name="رمز الصلاحية")
    is_allowed = models.BooleanField(default=True, verbose_name="مسموح")

    class Meta:
        verbose_name = "صلاحية دور في عيادة"
        verbose_name_plural = "صلاحيات الأدوار في العيادات"
        constraints = [
            models.UniqueConstraint(
                fields=["clinic", "role", "permission_code"],
                name="unique_clinic_role_permission",
            )
        ]

    def __str__(self):
        return f"{self.clinic.clinic_name} | {self.role} | {self.permission_code}"
