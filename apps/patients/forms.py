from django import forms
from .models import MedicalHistory, Patient


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            "first_name", "father_name", "last_name", "date_of_birth", "gender",
            "phone", "whatsapp", "email", "city", "address",
            "guardian_name", "guardian_phone", "emergency_phone", "notes", "status",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "father_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "last_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control-dc", "type": "date"}),
            "gender": forms.Select(attrs={"class": "form-control-dc"}),
            "phone": forms.TextInput(attrs={"class": "form-control-dc", "placeholder": "+963..."}),
            "whatsapp": forms.TextInput(attrs={"class": "form-control-dc"}),
            "email": forms.EmailInput(attrs={"class": "form-control-dc"}),
            "city": forms.TextInput(attrs={"class": "form-control-dc"}),
            "address": forms.TextInput(attrs={"class": "form-control-dc"}),
            "guardian_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "guardian_phone": forms.TextInput(attrs={"class": "form-control-dc"}),
            "emergency_phone": forms.TextInput(attrs={"class": "form-control-dc"}),
            "notes": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
            "status": forms.Select(attrs={"class": "form-control-dc"}),
        }


class MedicalHistoryForm(forms.ModelForm):
    class Meta:
        model = MedicalHistory
        exclude = ["id", "clinic", "patient", "created_at", "updated_at", "created_by", "updated_by", "is_active", "is_deleted", "deleted_at"]
        widgets = {
            "drug_allergies": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
            "current_medications": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
            "chronic_diseases": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
            "past_surgeries": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
            "infectious_diseases": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
            "doctor_notes": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
        }
