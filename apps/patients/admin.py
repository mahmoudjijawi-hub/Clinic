from django.contrib import admin
from .models import MedicalHistory, Patient

admin.site.register(Patient)
admin.site.register(MedicalHistory)
