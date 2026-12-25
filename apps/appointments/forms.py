from django import forms
from apps.accounts.models import User
from apps.patients.models import Patient
from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["patient", "doctor", "service_name", "chair_number", "appointment_date", "start_time", "end_time", "status", "notes"]
        widgets = {
            "patient": forms.Select(attrs={"class": "form-control-dc"}),
            "doctor": forms.Select(attrs={"class": "form-control-dc"}),
            "service_name": forms.TextInput(attrs={"class": "form-control-dc"}),
            "chair_number": forms.TextInput(attrs={"class": "form-control-dc"}),
            "appointment_date": forms.DateInput(attrs={"class": "form-control-dc", "type": "date"}),
            "start_time": forms.TimeInput(attrs={"class": "form-control-dc", "type": "time"}),
            "end_time": forms.TimeInput(attrs={"class": "form-control-dc", "type": "time"}),
            "status": forms.Select(attrs={"class": "form-control-dc"}),
            "notes": forms.Textarea(attrs={"class": "form-control-dc", "rows": 2, "style": "height:auto;padding:10px 14px;"}),
        }

    def __init__(self, *args, clinic=None, **kwargs):
        super().__init__(*args, **kwargs)
        if clinic:
            self.fields["patient"].queryset = Patient.objects.filter(clinic=clinic, is_deleted=False)
            self.fields["doctor"].queryset = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True)

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_time")
        end = cleaned.get("end_time")
        if start and end and end <= start:
            raise forms.ValidationError("يجب أن يكون وقت النهاية بعد وقت البداية.")
        return cleaned
