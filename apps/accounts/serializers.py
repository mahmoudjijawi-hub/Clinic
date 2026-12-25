"""مسلسلات REST API للمستخدمين وتسجيل الدخول."""
from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    clinic_name = serializers.CharField(source="clinic.clinic_name", read_only=True, default=None)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "avatar",
            "clinic",
            "clinic_name",
            "role",
            "role_display",
            "is_active",
            "last_login",
            "date_joined",
        ]
        read_only_fields = ["id", "clinic", "last_login", "date_joined"]


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, attrs):
        email = attrs.get("email", "").lower()
        password = attrs.get("password", "")
        user = authenticate(request=self.context.get("request"), email=email, password=password)
        if not user:
            raise serializers.ValidationError("البريد الإلكتروني أو كلمة المرور غير صحيحة.")
        if not user.is_active or user.is_deleted:
            raise serializers.ValidationError("هذا الحساب معطل. يرجى التواصل مع الإدارة.")
        attrs["user"] = user
        return attrs
