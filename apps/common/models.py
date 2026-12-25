"""النماذج الأساسية المشتركة ونظام الحذف المرن (Soft Delete) وعزل العيادات."""
import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone


class SoftDeleteQuerySet(models.QuerySet):
    """QuerySet يدعم الحذف المرن بدلاً من الحذف النهائي."""

    def delete(self):
        return super().update(is_deleted=True, is_active=False, deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()

    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def for_clinic(self, clinic):
        """تصفية السجلات لتعود لعيادة محددة فقط."""
        return self.filter(clinic=clinic)


class SoftDeleteManager(models.Manager):
    """المدير الافتراضي الذي يستثني السجلات المحذوفة مرناً."""

    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)

    def for_clinic(self, clinic):
        return self.get_queryset().filter(clinic=clinic)


class AllObjectsManager(models.Manager):
    """مدير يعرض جميع السجلات بما فيها المحذوفة مرناً (للتدقيق والإدارة)."""

    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db)


class BaseModel(models.Model):
    """
    النموذج الأساسي المشترك لجميع الكيانات الرئيسية في النظام.
    يستخدم UUID كمفتاح أساسي ويدعم تتبع التعديلات والحذف المرن.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, verbose_name="المعرف")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ آخر تحديث")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_created",
        verbose_name="أنشئ بواسطة",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_updated",
        verbose_name="حُدّث بواسطة",
    )
    is_active = models.BooleanField(default=True, verbose_name="نشط")
    is_deleted = models.BooleanField(default=False, verbose_name="محذوف")
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name="تاريخ الحذف")

    objects = SoftDeleteManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def delete(self, using=None, keep_parents=False):
        """حذف مرن يحافظ على السجل الطبي والمالي في قاعدة البيانات."""
        self.is_deleted = True
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "is_active", "deleted_at", "updated_at"])

    def restore(self):
        """استعادة سجل محذوف مرناً."""
        self.is_deleted = False
        self.is_active = True
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "is_active", "deleted_at", "updated_at"])


class TenantBaseModel(BaseModel):
    """
    نموذج أساسي لكل كيان تابع لعيادة محددة (Multi-Tenant).
    يفرض وجود علاقة إلزامية مع نموذج Clinic لضمان عزل البيانات.
    """

    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.PROTECT,
        related_name="%(app_label)s_%(class)s_set",
        verbose_name="العيادة",
    )

    class Meta:
        abstract = True
        ordering = ["-created_at"]
