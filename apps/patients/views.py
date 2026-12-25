from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from apps.common.tenant_utils import get_active_clinic, scope_qs
from .forms import MedicalHistoryForm, PatientForm
from .models import MedicalHistory, Patient


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {
        "active_nav": nav,
        "current_clinic": clinic,
        "current_subscription": clinic.current_subscription if clinic else None,
    }


@login_required
def patient_list(request):
    qs = scope_qs(Patient.objects.all(), request.user)
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if q:
        qs = qs.filter(
            Q(first_name__icontains=q)
            | Q(father_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(phone__icontains=q)
            | Q(patient_number__icontains=q)
        )
    if status:
        qs = qs.filter(status=status)

    page_obj = Paginator(qs.order_by("-created_at"), 15).get_page(request.GET.get("page"))
    return render(request, "patients/list.html", {
        **_ctx(request, "patients"),
        "page_obj": page_obj,
        "q": q,
        "selected_status": status,
        "total_count": qs.count(),
    })


@login_required
def patient_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "يرجى تسجيل الدخول بحساب عيادة لإضافة مرضى.")
        return redirect("patients:list")

    form = PatientForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phone = form.cleaned_data["phone"]
        duplicate = Patient.objects.filter(clinic=clinic, phone=phone).first()
        if duplicate and "confirm_duplicate" not in request.POST:
            messages.warning(request, f"تنبيه: يوجد مريض مسجل مسبقاً بنفس رقم الهاتف ({duplicate.full_name} - {duplicate.patient_number}).")
        patient = form.save(commit=False)
        patient.clinic = clinic
        patient.created_by = request.user
        patient.save()
        MedicalHistory.objects.create(clinic=clinic, patient=patient, created_by=request.user)
        messages.success(request, f"تم تسجيل المريض {patient.full_name} برقم {patient.patient_number}.")
        return redirect("patients:detail", patient_id=patient.id)

    return render(request, "patients/form.html", {
        **_ctx(request, "patients"),
        "form": form,
        "page_heading": "إضافة مريض جديد",
    })


@login_required
def patient_detail(request, patient_id):
    patient = get_object_or_404(scope_qs(Patient.objects.all(), request.user), id=patient_id)
    history, _ = MedicalHistory.objects.get_or_create(
        patient=patient,
        defaults={"clinic": patient.clinic, "created_by": request.user},
    )

    if request.method == "POST" and request.POST.get("action") == "save_medical_history":
        h_form = MedicalHistoryForm(request.POST, instance=history)
        if h_form.is_valid():
            obj = h_form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "تم تحديث التاريخ الطبي بنجاح.")
            return redirect(f"{request.path}?tab=medical")
    else:
        h_form = MedicalHistoryForm(instance=history)

    tab = request.GET.get("tab", "info")
    # جلب السجلات المرتبطة بالمريض بأمان
    appointments = patient.appointments.order_by("-appointment_date", "-start_time")[:10] if hasattr(patient, "appointments") else []
    treatments = patient.treatment_plans.order_by("-created_at")[:10] if hasattr(patient, "treatment_plans") else []
    visits = patient.visits.order_by("-visit_date")[:10] if hasattr(patient, "visits") else []
    invoices = patient.invoices.order_by("-issue_date")[:10] if hasattr(patient, "invoices") else []
    prescriptions = patient.prescriptions.order_by("-created_at")[:10] if hasattr(patient, "prescriptions") else []
    attachments = patient.attachments.order_by("-created_at")[:12] if hasattr(patient, "attachments") else []

    return render(request, "patients/detail.html", {
        **_ctx(request, "patients"),
        "patient": patient,
        "history": history,
        "h_form": h_form,
        "tab": tab,
        "appointments": appointments,
        "treatments": treatments,
        "visits": visits,
        "invoices": invoices,
        "prescriptions": prescriptions,
        "attachments": attachments,
    })


@login_required
def patient_edit(request, patient_id):
    patient = get_object_or_404(scope_qs(Patient.objects.all(), request.user), id=patient_id)
    form = PatientForm(request.POST or None, instance=patient)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "تم تحديث بيانات المريض بنجاح.")
        return redirect("patients:detail", patient_id=patient.id)

    return render(request, "patients/form.html", {
        **_ctx(request, "patients"),
        "form": form,
        "patient": patient,
        "page_heading": f"تعديل بيانات المريض: {patient.full_name}",
    })


@login_required
def patient_delete(request, patient_id):
    patient = get_object_or_404(scope_qs(Patient.objects.all(), request.user), id=patient_id)
    if request.method == "POST":
        patient.status = "ARCHIVED"
        patient.save(update_fields=["status", "updated_at"])
        messages.success(request, f"تمت أرشفة ملف المريض {patient.full_name} مع الحفاظ على السجل الطبي.")
    return redirect("patients:list")
