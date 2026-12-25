"""مسلسلات REST API لنماذج العيادات."""
from rest_framework import serializers
from .models import Clinic, ClinicSettings


class ClinicSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClinicSettings
        fields = [
            "id",
            "default_appointment_duration",
            "working_days",
            "working_hours_start",
            "working_hours_end",
            "online_booking_enabled",
            "patient_portal_enabled",
            "primary_color",
            "secondary_color",
            "invoice_prefix",
            "patient_prefix",
        ]
        read_only_fields = ["id"]


class ClinicSerializer(serializers.ModelSerializer):
    settings = ClinicSettingsSerializer(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Clinic
        fields = [
            "id",
            "clinic_name",
            "clinic_slug",
            "logo",
            "owner",
            "phone",
            "whatsapp",
            "email",
            "address",
            "country",
            "city",
            "currency",
            "timezone",
            "language",
            "status",
            "status_display",
            "settings",
            "created_at",
        ]
        read_only_fields = ["id", "clinic_slug", "owner", "status", "created_at"]
