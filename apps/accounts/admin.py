from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import ClinicRolePermission, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("-date_joined",)
    list_display = ("email", "first_name", "last_name", "role", "clinic", "is_active")
    list_filter = ("role", "is_active", "is_staff", "clinic")
    search_fields = ("email", "first_name", "last_name", "phone")
    readonly_fields = ("id", "date_joined", "last_login")

    fieldsets = (
        ("بيانات الدخول", {"fields": ("id", "email", "password")}),
        ("المعلومات الشخصية", {"fields": ("first_name", "last_name", "phone", "avatar")}),
        ("العيادة والدور", {"fields": ("clinic", "role", "two_factor_enabled")}),
        ("الصلاحيات", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("التواريخ", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name", "clinic", "role", "password1", "password2"),
            },
        ),
    )


@admin.register(ClinicRolePermission)
class ClinicRolePermissionAdmin(admin.ModelAdmin):
    list_display = ("clinic", "role", "permission_code", "is_allowed")
    list_filter = ("role", "is_allowed", "clinic")
    search_fields = ("permission_code", "clinic__clinic_name")
