"""واجهات الويب للمرحلة الثانية: الموظفون، الصلاحيات، الملف الشخصي، إعدادات العيادة والاشتراك."""
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.clinics.models import ClinicSettings
from .forms import (
    CLINIC_STAFF_ROLES,
    ClinicProfileForm,
    ClinicSettingsForm,
    ProfileUpdateForm,
    StaffCreateForm,
    StaffUpdateForm,
)
from .models import ClinicRolePermission, User, UserRole
from .permissions_catalog import (
    CUSTOMIZABLE_ROLES,
    DEFAULT_ROLE_PERMISSIONS,
    PERMISSION_GROUPS,
    user_has_clinic_permission,
)
from .services import create_clinic_user


def _base_context(request, active_nav):
    clinic = getattr(request.user, "clinic", None)
    subscription = clinic.current_subscription if clinic else None
    return {
        "active_nav": active_nav,
        "current_clinic": clinic,
        "current_subscription": subscription,
    }


def _require_clinic_admin_or_perm(request, perm_code):
    """التحقق من صلاحية المستخدم داخل العيادة وعرض رسالة رفض واضحة عند عدم التصريح."""
    if not request.user.clinic_id and not request.user.is_super_admin:
        messages.error(request, "هذا الحساب غير مرتبط بعيادة.")
        return False
    if not user_has_clinic_permission(request.user, perm_code):
        messages.error(request, "ليس لديك صلاحية للوصول إلى هذه الصفحة.")
        return False
    return True


@login_required
def staff_list(request):
    """عرض قائمة الأطباء والموظفين للعيادة الحالية فقط مع البحث والتصفية."""
    if not _require_clinic_admin_or_perm(request, "staff.manage"):
        return redirect("dashboard:index")

    clinic = request.user.clinic
    if clinic:
        qs = User.objects.filter(clinic=clinic, is_deleted=False)
    else:
        # Super Admin يرى جميع المستخدمين عند عدم ربطه بعيادة محددة
        qs = User.objects.select_related("clinic").filter(is_deleted=False)

    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "").strip()
    status_filter = request.GET.get("status", "").strip()

    if q:
        qs = qs.filter(
            Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
            | Q(phone__icontains=q)
        )
    if role:
        qs = qs.filter(role=role)
    if status_filter == "active":
        qs = qs.filter(is_active=True)
    elif status_filter == "inactive":
        qs = qs.filter(is_active=False)

    paginator = Paginator(qs.order_by("-date_joined"), 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    active_count = qs.filter(is_active=True).count() if clinic else None
    max_users = clinic.current_subscription.plan.max_users if (clinic and clinic.current_subscription) else None

    context = {
        **_base_context(request, "staff"),
        "page_obj": page_obj,
        "q": q,
        "selected_role": role,
        "selected_status": status_filter,
        "roles": CLINIC_STAFF_ROLES,
        "active_count": active_count,
        "max_users": max_users,
    }
    return render(request, "accounts/staff_list.html", context)


@login_required
def staff_create(request):
    """إضافة طبيب أو موظف جديد داخل العيادة الحالية مع التحقق من حدود الباقة."""
    if not _require_clinic_admin_or_perm(request, "staff.manage"):
        return redirect("dashboard:index")

    clinic = request.user.clinic
    if not clinic:
        messages.warning(request, "لإضافة موظف، سجّل الدخول بحساب مالك عيادة.")
        return redirect("accounts:staff_list")

    form = StaffCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            create_clinic_user(
                clinic=clinic,
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
                role=form.cleaned_data["role"],
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                phone=form.cleaned_data["phone"],
                created_by=request.user,
            )
            messages.success(request, "تمت إضافة الموظف بنجاح.")
            return redirect("accounts:staff_list")
        except ValidationError as exc:
            messages.error(request, exc.message if hasattr(exc, "message") else str(exc))

    context = {
        **_base_context(request, "staff"),
        "form": form,
        "page_heading": "إضافة طبيب أو موظف جديد",
        "submit_label": "حفظ الموظف",
    }
    return render(request, "accounts/staff_form.html", context)


@login_required
def staff_edit(request, user_id):
    """تعديل بيانات موظف (مع عزل كامل يمنع تعديل موظفي عيادة أخرى)."""
    if not _require_clinic_admin_or_perm(request, "staff.manage"):
        return redirect("dashboard:index")

    clinic = request.user.clinic
    qs = User.objects.filter(is_deleted=False)
    if clinic:
        qs = qs.filter(clinic=clinic)
    member = get_object_or_404(qs, id=user_id)

    form = StaffUpdateForm(request.POST or None, instance=member)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        if updated.id == request.user.id and not updated.is_active:
            messages.error(request, "لا يمكنك تعطيل حسابك الشخصي أثناء تسجيل الدخول.")
        else:
            updated.save()
            messages.success(request, "تم تحديث بيانات الموظف بنجاح.")
            return redirect("accounts:staff_list")

    context = {
        **_base_context(request, "staff"),
        "form": form,
        "member": member,
        "page_heading": f"تعديل بيانات: {member.full_name}",
        "submit_label": "حفظ التعديلات",
    }
    return render(request, "accounts/staff_form.html", context)


@login_required
@require_POST
def staff_toggle_active(request, user_id):
    """تفعيل أو تعطيل حساب موظف داخل العيادة الحالية."""
    if not _require_clinic_admin_or_perm(request, "staff.manage"):
        return redirect("dashboard:index")

    clinic = request.user.clinic
    qs = User.objects.filter(is_deleted=False)
    if clinic:
        qs = qs.filter(clinic=clinic)
    member = get_object_or_404(qs, id=user_id)

    if member.id == request.user.id:
        messages.error(request, "لا يمكنك تعطيل حسابك الشخصي.")
        return redirect("accounts:staff_list")

    member.is_active = not member.is_active
    member.save(update_fields=["is_active"])
    state_label = "تفعيل" if member.is_active else "تعطيل"
    messages.success(request, f"تم {state_label} حساب {member.full_name} بنجاح.")
    return redirect("accounts:staff_list")


@login_required
def permissions_matrix(request):
    """مصفوفة تخصيص صلاحيات الأدوار داخل العيادة الحالية."""
    if not _require_clinic_admin_or_perm(request, "staff.manage"):
        return redirect("dashboard:index")

    clinic = request.user.clinic
    if not clinic:
        messages.warning(request, "تخصيص الصلاحيات متاح داخل حساب العيادة.")
        return redirect("accounts:staff_list")

    if request.method == "POST":
        for role_code, _ in CUSTOMIZABLE_ROLES:
            for _, perms in PERMISSION_GROUPS:
                for perm_code, _ in perms:
                    field_name = f"perm__{role_code}__{perm_code}"
                    is_allowed = field_name in request.POST
                    ClinicRolePermission.objects.update_or_create(
                        clinic=clinic,
                        role=role_code,
                        permission_code=perm_code,
                        defaults={"is_allowed": is_allowed, "updated_by": request.user},
                    )
        messages.success(request, "تم حفظ صلاحيات الأدوار بنجاح.")
        return redirect("accounts:permissions_matrix")

    # بناء حالة الصلاحيات الحالية للعرض في الجدول
    saved_map = {
        (item.role, item.permission_code): item.is_allowed
        for item in ClinicRolePermission.objects.filter(clinic=clinic)
    }

    groups_data = []
    for group_title, perms in PERMISSION_GROUPS:
        rows = []
        for perm_code, perm_label in perms:
            cells = []
            for role_code, role_label in CUSTOMIZABLE_ROLES:
                if (role_code, perm_code) in saved_map:
                    checked = saved_map[(role_code, perm_code)]
                else:
                    checked = perm_code in DEFAULT_ROLE_PERMISSIONS.get(role_code, set())
                cells.append({
                    "role_code": role_code,
                    "field_name": f"perm__{role_code}__{perm_code}",
                    "checked": checked,
                })
            rows.append({"code": perm_code, "label": perm_label, "cells": cells})
        groups_data.append({"title": group_title, "rows": rows})

    context = {
        **_base_context(request, "permissions"),
        "roles": CUSTOMIZABLE_ROLES,
        "groups_data": groups_data,
    }
    return render(request, "accounts/permissions_matrix.html", context)


@login_required
def profile_view(request):
    """عرض وتعديل الملف الشخصي للمستخدم المسجل دخوله."""
    form = ProfileUpdateForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "تم تحديث ملفك الشخصي بنجاح.")
        return redirect("accounts:profile")

    context = {
        **_base_context(request, "profile"),
        "form": form,
    }
    return render(request, "accounts/profile.html", context)


@login_required
def change_password_view(request):
    """تغيير كلمة المرور مع الحفاظ على جلسة المستخدم نشطة."""
    form = PasswordChangeForm(request.user, request.POST or None)
    for field in form.fields.values():
        field.widget.attrs["class"] = "form-control-dc"

    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "تم تغيير كلمة المرور بنجاح.")
        return redirect("accounts:profile")

    context = {
        **_base_context(request, "profile"),
        "form": form,
    }
    return render(request, "accounts/change_password.html", context)


@login_required
def clinic_settings_view(request):
    """إعدادات العيادة الحالية (مرتبطة بـ Clinic و ClinicSettings)."""
    if not _require_clinic_admin_or_perm(request, "settings.manage"):
        return redirect("dashboard:index")

    clinic = request.user.clinic
    if not clinic:
        messages.warning(request, "هذه الصفحة مخصصة لحسابات العيادات.")
        return redirect("dashboard:index")

    settings_obj, _ = ClinicSettings.objects.get_or_create(clinic=clinic)

    clinic_form = ClinicProfileForm(request.POST or None, instance=clinic)
    settings_form = ClinicSettingsForm(request.POST or None, instance=settings_obj)

    if request.method == "POST" and clinic_form.is_valid() and settings_form.is_valid():
        clinic_obj = clinic_form.save(commit=False)
        clinic_obj.updated_by = request.user
        clinic_obj.save()

        s_obj = settings_form.save(commit=False)
        s_obj.updated_by = request.user
        s_obj.save()

        messages.success(request, "تم حفظ إعدادات العيادة بنجاح.")
        return redirect("accounts:clinic_settings")

    context = {
        **_base_context(request, "settings"),
        "clinic_form": clinic_form,
        "settings_form": settings_form,
    }
    return render(request, "accounts/clinic_settings.html", context)


@login_required
def subscription_info_view(request):
    """عرض تفاصيل اشتراك العيادة الحالية وحدود الباقة وسجل الدفعات."""
    clinic = request.user.clinic
    if not clinic:
        messages.warning(request, "لا يوجد اشتراك مرتبط بحساب مدير المنصة.")
        return redirect("dashboard:index")

    subscription = clinic.current_subscription
    payments = subscription.payments.all().order_by("-paid_at") if subscription else []
    users_used = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True).count()
    doctors_used = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True, role=UserRole.DENTIST).count()

    max_users = subscription.plan.max_users if subscription else 0
    max_doctors = subscription.plan.max_doctors if subscription else 0
    users_pct = min(100, int((users_used / max_users) * 100)) if max_users else 0
    doctors_pct = min(100, int((doctors_used / max_doctors) * 100)) if max_doctors else 0

    context = {
        **_base_context(request, "subscription"),
        "subscription": subscription,
        "payments": payments,
        "users_used": users_used,
        "max_users": max_users,
        "users_pct": users_pct,
        "doctors_used": doctors_used,
        "max_doctors": max_doctors,
        "doctors_pct": doctors_pct,
    }
    return render(request, "accounts/subscription.html", context)
