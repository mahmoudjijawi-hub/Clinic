from django.contrib import admin
from .models import Clinic, ClinicSettings


class ClinicSettingsInline(admin.StackedInline):
    model = ClinicSettings
    can_delete = False
    extra = 0


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ("clinic_name", "clinic_slug", "phone", "currency", "status", "created_at")
    list_filter = ("status", "country", "currency", "language")
    search_fields = ("clinic_name", "clinic_slug", "phone", "email")
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [ClinicSettingsInline]
