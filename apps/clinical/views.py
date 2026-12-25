from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from apps.accounts.models import User
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.patients.models import Patient
from .models import MedicalAttachment, Prescription


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {"active_nav": nav, "current_clinic": clinic, "current_subscription": clinic.current_subscription if clinic else None}


@login_required
def radiology_list(request):
    clinic = get_active_clinic(request.user)
    files = scope_qs(MedicalAttachment.objects.select_related("patient"), request.user)
    patients = scope_qs(Patient.objects.all(), request.user)

    if request.method == "POST":
        if not clinic:
            messages.error(request, "سجّل الدخول بحساب عيادة لرفع الملفات.")
            return redirect("clinical:radiology_list")
        uploaded = request.FILES.get("file")
        patient = get_object_or_404(patients, id=request.POST.get("patient"))
        if uploaded:
            att = MedicalAttachment(
                clinic=clinic,
                patient=patient,
                title=request.POST.get("title", "ملف طبي").strip(),
                category=request.POST.get("category", "XRAY"),
                tooth_number=request.POST.get("tooth_number", "").strip(),
                file=uploaded,
                notes=request.POST.get("notes", "").strip(),
                created_by=request.user,
            )
            try:
                att.full_clean()
                att.save()
                messages.success(request, "تم رفع الملف الطبي بنجاح وتأمينه داخل حساب العيادة.")
            except Exception as exc:
                messages.error(request, f"تعذر رفع الملف: {exc}")
            return redirect("clinical:radiology_list")

    return render(request, "clinical/radiology.html", {
        **_ctx(request, "radiology"),
        "files": files,
        "patients": patients,
        "categories": MedicalAttachment.CATEGORY_CHOICES,
    })


@login_required
def download_medical_file(request, file_id):
    """تنزيل خاص محمي يتحقق من ملكية العيادة قبل إرسال الملف."""
    att = get_object_or_404(scope_qs(MedicalAttachment.objects.all(), request.user), id=file_id)
    if not att.file:
        raise Http404("الملف غير موجود.")
    return FileResponse(att.file.open("rb"), as_attachment=False)


@login_required
def prescription_list(request):
    items = scope_qs(Prescription.objects.select_related("patient", "doctor"), request.user)
    return render(request, "clinical/prescriptions.html", {**_ctx(request, "prescriptions"), "prescriptions": items})


@login_required
def prescription_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
        return redirect("clinical:prescription_list")
    patients = Patient.objects.filter(clinic=clinic, is_deleted=False)
    doctors = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True)

    if request.method == "POST":
        patient = get_object_or_404(patients, id=request.POST.get("patient"))
        doctor = doctors.filter(id=request.POST.get("doctor")).first() if request.POST.get("doctor") else request.user
        rx = Prescription.objects.create(
            clinic=clinic,
            patient=patient,
            doctor=doctor,
            diagnosis=request.POST.get("diagnosis", "").strip(),
            medications_text=request.POST.get("medications_text", "").strip(),
            notes=request.POST.get("notes", "").strip(),
            created_by=request.user,
        )
        messages.success(request, "تم حفظ الوصفة الطبية بنجاح.")
        return redirect("clinical:prescription_print", rx_id=rx.id)

    return render(request, "clinical/prescription_form.html", {
        **_ctx(request, "prescriptions"),
        "patients": patients,
        "doctors": doctors,
    })


@login_required
def prescription_print(request, rx_id):
    rx = get_object_or_404(scope_qs(Prescription.objects.select_related("patient", "doctor", "clinic"), request.user), id=rx_id)
    return render(request, "clinical/prescription_print.html", {"rx": rx})
