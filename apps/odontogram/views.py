import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.patients.models import Patient
from .models import TOOTH_STATUS_COLORS, ToothHistoryLog, ToothRecord, ToothStatus


def _ctx(request):
    clinic = get_active_clinic(request.user)
    return {
        "active_nav": "odontogram",
        "current_clinic": clinic,
        "current_subscription": clinic.current_subscription if clinic else None,
    }


@login_required
def odontogram_index(request):
    """اختيار مريض لفتح خريطة الأسنان التفاعلية الخاصة به."""
    patients = scope_qs(Patient.objects.all(), request.user).order_by("-created_at")[:50]
    first_patient = patients.first()
    if request.GET.get("patient"):
        return redirect("odontogram:patient_chart", patient_id=request.GET.get("patient"))
    return render(request, "odontogram/index.html", {
        **_ctx(request),
        "patients": patients,
        "selected_patient": first_patient,
    })


@login_required
def patient_odontogram(request, patient_id):
    patient = get_object_or_404(scope_qs(Patient.objects.all(), request.user), id=patient_id)
    records = {
        r.tooth_number: {
            "status": r.status,
            "status_display": r.get_status_display(),
            "color": TOOTH_STATUS_COLORS.get(r.status, "#E2E8F0"),
            "surfaces": r.surfaces,
            "diagnosis": r.diagnosis,
            "notes": r.notes,
        }
        for r in ToothRecord.objects.filter(clinic=patient.clinic, patient=patient)
    }
    history = ToothHistoryLog.objects.filter(clinic=patient.clinic, patient=patient).select_related("doctor")[:25]
    patients = scope_qs(Patient.objects.all(), request.user).order_by("first_name")[:100]

    legend = [
        {"code": code, "label": label, "color": TOOTH_STATUS_COLORS.get(code, "#CBD5E1")}
        for code, label in ToothStatus.choices
    ]

    return render(request, "odontogram/chart.html", {
        **_ctx(request),
        "patient": patient,
        "patients": patients,
        "records_json": json.dumps(records, ensure_ascii=False),
        "colors_json": json.dumps(TOOTH_STATUS_COLORS),
        "statuses": ToothStatus.choices,
        "legend": legend,
        "history": history,
        "upper_perm": ["18", "17", "16", "15", "14", "13", "12", "11", "21", "22", "23", "24", "25", "26", "27", "28"],
        "lower_perm": ["48", "47", "46", "45", "44", "43", "42", "41", "31", "32", "33", "34", "35", "36", "37", "38"],
        "upper_prim": ["55", "54", "53", "52", "51", "61", "62", "63", "64", "65"],
        "lower_prim": ["85", "84", "83", "82", "81", "71", "72", "73", "74", "75"],
    })


@login_required
@require_POST
def save_tooth_status(request, patient_id):
    patient = get_object_or_404(scope_qs(Patient.objects.all(), request.user), id=patient_id)
    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"success": False, "message": "بيانات غير صالحة"}, status=400)

    tooth_number = str(data.get("tooth_number", "")).strip()
    new_status = str(data.get("status", "HEALTHY")).strip()
    surfaces = str(data.get("surfaces", "")).strip()
    diagnosis = str(data.get("diagnosis", "")).strip()
    notes = str(data.get("notes", "")).strip()

    if not tooth_number or new_status not in ToothStatus.values:
        return JsonResponse({"success": False, "message": "رقم السن أو الحالة غير صالحة"}, status=400)

    record, created = ToothRecord.objects.get_or_create(
        clinic=patient.clinic,
        patient=patient,
        tooth_number=tooth_number,
        defaults={
            "status": new_status,
            "surfaces": surfaces,
            "diagnosis": diagnosis,
            "notes": notes,
            "doctor": request.user,
            "created_by": request.user,
        },
    )
    prev_status = "" if created else record.status
    if not created:
        record.status = new_status
        record.surfaces = surfaces
        record.diagnosis = diagnosis
        record.notes = notes
        record.doctor = request.user
        record.updated_by = request.user
        record.save()

    ToothHistoryLog.objects.create(
        clinic=patient.clinic,
        patient=patient,
        tooth_number=tooth_number,
        previous_status=prev_status,
        new_status=new_status,
        surfaces=surfaces,
        diagnosis=diagnosis,
        notes=notes,
        doctor=request.user,
        created_by=request.user,
    )

    return JsonResponse({
        "success": True,
        "message": f"تم حفظ حالة السن {tooth_number} بنجاح",
        "data": {
            "tooth_number": tooth_number,
            "status": new_status,
            "status_display": dict(ToothStatus.choices).get(new_status, new_status),
            "color": TOOTH_STATUS_COLORS.get(new_status, "#E2E8F0"),
            "surfaces": surfaces,
            "diagnosis": diagnosis,
            "notes": notes,
        },
    })
