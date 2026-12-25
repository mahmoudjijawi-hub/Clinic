"""نماذج الإدخال والتحقق للمستخدمين والملف الشخصي وإعدادات العيادة."""
from django import forms
from django.contrib.auth.password_validation import validate_password
from apps.clinics.models import Clinic, ClinicSettings
from .models import User, UserRole

CLINIC_STAFF_ROLES = [
    (value, label)
    for value, label in UserRole.choices
    if value != UserRole.SUPER_ADMIN
]


class StaffCreateForm(forms.ModelForm):
    """نموذج إضافة طبيب أو موظف جديد داخل العيادة الحالية."""

    password = forms.CharField(
        label="كلمة المرور",
        widget=forms.PasswordInput(attrs={"class": "form-control-dc", "placeholder": "8 أحرف على الأقل"}),
    )
    role = forms.ChoiceField(
        label="الدور الوظيفي",
        choices=CLINIC_STAFF_ROLES,
        widget=forms.Select(attrs={"class": "form-control-dc"}),
    )

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone", "role", "password"]
        labels = {
            "first_name": "الاسم الأول",
            "last_name": "اسم العائلة",
            "email": "البريد الإلكتروني",
            "phone": "رقم الهاتف",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "last_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "email": forms.EmailInput(attrs={"class": "form-control-dc"}),
            "phone": forms.TextInput(attrs={"class": "form-control-dc", "placeholder": "+963..."}),
        }

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password


class StaffUpdateForm(forms.ModelForm):
    """نموذج تعديل بيانات موظف داخل العيادة."""

    role = forms.ChoiceField(
        label="الدور الوظيفي",
        choices=CLINIC_STAFF_ROLES,
        widget=forms.Select(attrs={"class": "form-control-dc"}),
    )

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone", "role", "is_active"]
        labels = {
            "first_name": "الاسم الأول",
            "last_name": "اسم العائلة",
            "phone": "رقم الهاتف",
            "is_active": "حساب نشط",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "last_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "phone": forms.TextInput(attrs={"class": "form-control-dc"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class ProfileUpdateForm(forms.ModelForm):
    """تحديث بيانات الملف الشخصي للمستخدم الحالي."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone"]
        labels = {
            "first_name": "الاسم الأول",
            "last_name": "اسم العائلة",
            "phone": "رقم الهاتف",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "last_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "phone": forms.TextInput(attrs={"class": "form-control-dc"}),
        }


class ClinicProfileForm(forms.ModelForm):
    """تحديث البيانات الأساسية للعيادة."""

    class Meta:
        model = Clinic
        fields = ["clinic_name", "phone", "whatsapp", "email", "address", "country", "city", "currency", "language"]
        labels = {
            "clinic_name": "اسم العيادة",
            "phone": "رقم الهاتف",
            "whatsapp": "رقم واتساب",
            "email": "البريد الإلكتروني",
            "address": "العنوان",
            "country": "الدولة",
            "city": "المدينة",
            "currency": "العملة",
            "language": "اللغة الافتراضية",
        }
        widgets = {
            "clinic_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "phone": forms.TextInput(attrs={"class": "form-control-dc"}),
            "whatsapp": forms.TextInput(attrs={"class": "form-control-dc"}),
            "email": forms.EmailInput(attrs={"class": "form-control-dc"}),
            "address": forms.TextInput(attrs={"class": "form-control-dc"}),
            "country": forms.TextInput(attrs={"class": "form-control-dc"}),
            "city": forms.TextInput(attrs={"class": "form-control-dc"}),
            "currency": forms.TextInput(attrs={"class": "form-control-dc"}),
            "language": forms.Select(attrs={"class": "form-control-dc"}),
        }


class ClinicSettingsForm(forms.ModelForm):
    """تحديث الإعدادات التشغيلية للعيادة."""

    class Meta:
        model = ClinicSettings
        fields = [
            "default_appointment_duration",
            "working_hours_start",
            "working_hours_end",
            "online_booking_enabled",
            "patient_portal_enabled",
            "invoice_prefix",
            "patient_prefix",
            "primary_color",
            "secondary_color",
        ]
        labels = {
            "default_appointment_duration": "مدة الموعد الافتراضية (دقيقة)",
            "working_hours_start": "بداية الدوام",
            "working_hours_end": "نهاية الدوام",
            "online_booking_enabled": "تفعيل الحجز الإلكتروني",
            "patient_portal_enabled": "تفعيل بوابة المريض",
            "invoice_prefix": "بادئة أرقام الفواتير",
            "patient_prefix": "بادئة أرقام المرضى",
            "primary_color": "اللون الأساسي",
            "secondary_color": "اللون الثانوي",
        }
        widgets = {
            "default_appointment_duration": forms.NumberInput(attrs={"class": "form-control-dc", "min": 5}),
            "working_hours_start": forms.TimeInput(attrs={"class": "form-control-dc", "type": "time"}),
            "working_hours_end": forms.TimeInput(attrs={"class": "form-control-dc", "type": "time"}),
            "online_booking_enabled": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "patient_portal_enabled": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "invoice_prefix": forms.TextInput(attrs={"class": "form-control-dc"}),
            "patient_prefix": forms.TextInput(attrs={"class": "form-control-dc"}),
            "primary_color": forms.TextInput(attrs={"class": "form-control-dc", "type": "color"}),
            "secondary_color": forms.TextInput(attrs={"class": "form-control-dc", "type": "color"}),
        }
