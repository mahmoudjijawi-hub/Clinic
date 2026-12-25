from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.accounts.models import User
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.patients.models import Patient
from .models import PlanStatus, TreatmentPlan, Visit


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {"active_nav": nav, "current_clinic": clinic, "current_subscription": clinic.current_subscription if clinic else None}


@login_required
def treatment_list(request):
    plans = scope_qs(TreatmentPlan.objects.select_related("patient", "doctor"), request.user)
    return render(request, "treatments/list.html", {**_ctx(request, "treatments"), "plans": plans})


@login_required
def treatment_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
        return redirect("treatments:list")

    patients = Patient.objects.filter(clinic=clinic, is_deleted=False)
    doctors = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True)

    if request.method == "POST":
        patient = get_object_or_404(patients, id=request.POST.get("patient"))
        doctor = doctors.filter(id=request.POST.get("doctor")).first() if request.POST.get("doctor") else None
        plan = TreatmentPlan.objects.create(
            clinic=clinic,
            patient=patient,
            doctor=doctor,
            title=request.POST.get("title", "خطة علاج").strip(),
            diagnosis=request.POST.get("diagnosis", "").strip(),
            tooth_numbers=request.POST.get("tooth_numbers", "").strip(),
            estimated_cost=request.POST.get("estimated_cost") or 0,
            discount=request.POST.get("discount") or 0,
            total_sessions=int(request.POST.get("total_sessions") or 1),
            status=request.POST.get("status") or PlanStatus.DRAFT,
            notes=request.POST.get("notes", "").strip(),
            created_by=request.user,
        )
        messages.success(request, f"تم إنشاء خطة العلاج {plan.plan_number} بنجاح.")
        return redirect("treatments:list")

    return render(request, "treatments/form.html", {
        **_ctx(request, "treatments"),
        "patients": patients,
        "doctors": doctors,
        "statuses": PlanStatus.choices,
    })


@login_required
def treatment_update_status(request, plan_id):
    plan = get_object_or_404(scope_qs(TreatmentPlan.objects.all(), request.user), id=plan_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in PlanStatus.values:
            plan.status = new_status
        if request.POST.get("increment_session") == "1" and plan.completed_sessions < plan.total_sessions:
            plan.completed_sessions += 1
            if plan.completed_sessions >= plan.total_sessions:
                plan.status = PlanStatus.COMPLETED
        plan.updated_by = request.user
        plan.save()
        messages.success(request, "تم تحديث خطة العلاج.")
    return redirect("treatments:list")


@login_required
def visit_list(request):
    visits = scope_qs(Visit.objects.select_related("patient", "doctor", "treatment_plan"), request.user)
    return render(request, "treatments/visits.html", {**_ctx(request, "visits"), "visits": visits})


@login_required
def visit_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
        return redirect("treatments:visit_list")

    patients = Patient.objects.filter(clinic=clinic, is_deleted=False)
    doctors = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True)
    plans = TreatmentPlan.objects.filter(clinic=clinic, is_deleted=False)

    if request.method == "POST":
        patient = get_object_or_404(patients, id=request.POST.get("patient"))
        doctor = doctors.filter(id=request.POST.get("doctor")).first() if request.POST.get("doctor") else None
        plan = plans.filter(id=request.POST.get("treatment_plan")).first() if request.POST.get("treatment_plan") else None
        Visit.objects.create(
            clinic=clinic,
            patient=patient,
            doctor=doctor,
            treatment_plan=plan,
            reason=request.POST.get("reason", "جلسة علاجية").strip(),
            chief_complaint=request.POST.get("chief_complaint", "").strip(),
            examination=request.POST.get("examination", "").strip(),
            diagnosis=request.POST.get("diagnosis", "").strip(),
            procedures=request.POST.get("procedures", "").strip(),
            teeth_involved=request.POST.get("teeth_involved", "").strip(),
            materials_used=request.POST.get("materials_used", "").strip(),
            post_op_instructions=request.POST.get("post_op_instructions", "").strip(),
            notes=request.POST.get("notes", "").strip(),
            created_by=request.user,
        )
        messages.success(request, "تم توثيق الزيارة بنجاح.")
        return redirect("treatments:visit_list")

    return render(request, "treatments/visit_form.html", {
        **_ctx(request, "visits"),
        "patients": patients,
        "doctors": doctors,
        "plans": plans,
    })
