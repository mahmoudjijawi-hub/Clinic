"""مدققات الملفات الطبية والصور وأرقام الهواتف."""
import os
import re
from django.conf import settings
from django.core.exceptions import ValidationError


def validate_phone_number(value):
    """التحقق من صيغة رقم الهاتف الأساسية."""
    pattern = r"^\+?[0-9\s\-]{7,20}$"
    if not re.match(pattern, str(value).strip()):
        raise ValidationError("رقم الهاتف غير صالح.")


def validate_image_file(file_obj):
    """التحقق من نوع وحجم الصور المرفوعة."""
    ext = os.path.splitext(file_obj.name)[1].lower()
    allowed = getattr(settings, "ALLOWED_IMAGE_EXTENSIONS", [".jpg", ".jpeg", ".png"])
    if ext not in allowed:
        raise ValidationError(f"صيغة الصورة غير مدعومة. الصيغ المسموحة: {', '.join(allowed)}")

    max_mb = getattr(settings, "MAX_IMAGE_UPLOAD_MB", 5)
    if file_obj.size > max_mb * 1024 * 1024:
        raise ValidationError(f"حجم الصورة يتجاوز الحد المسموح ({max_mb} ميجابايت).")


def validate_medical_file(file_obj):
    """التحقق من نوع وحجم ملفات الأشعة والتقارير الطبية."""
    ext = os.path.splitext(file_obj.name)[1].lower()
    allowed = getattr(settings, "ALLOWED_MEDICAL_FILE_EXTENSIONS", [".jpg", ".jpeg", ".png", ".pdf"])
    if ext not in allowed:
        raise ValidationError(f"صيغة الملف غير مدعومة. الصيغ المسموحة: {', '.join(allowed)}")

    max_mb = getattr(settings, "MAX_MEDICAL_FILE_UPLOAD_MB", 15)
    if file_obj.size > max_mb * 1024 * 1024:
        raise ValidationError(f"حجم الملف يتجاوز الحد المسموح ({max_mb} ميجابايت).")
