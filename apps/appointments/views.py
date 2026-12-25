from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from apps.clinics.models import Clinic
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.patients.models import Patient
from .forms import AppointmentForm
from .models import APPOINTMENT_COLORS, Appointment, AppointmentStatus


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {
        "active_nav": nav,
        "current_clinic": clinic,
        "current_subscription": clinic.current_subscription if clinic else None,
    }


@login_required
def appointment_list(request):
    qs = scope_qs(Appointment.objects.select_related("patient", "doctor"), request.user)
    date_filter = request.GET.get("date", "").strip()
    status_filter = request.GET.get("status", "").strip()
    if date_filter:
        qs = qs.filter(appointment_date=date_filter)
    if status_filter:
        qs = qs.filter(status=status_filter)

    return render(request, "appointments/list.html", {
        **_ctx(request, "appointments"),
        "appointments": qs.order_by("appointment_date", "start_time")[:60],
        "statuses": AppointmentStatus.choices,
        "date_filter": date_filter,
        "status_filter": status_filter,
    })


@login_required
def appointments_events_json(request):
    """مصدر بيانات FullCalendar بصيغة JSON معزول للعيادة الحالية."""
    qs = scope_qs(Appointment.objects.select_related("patient", "doctor"), request.user)
    events = []
    for apt in qs[:300]:
        events.append({
            "id": str(apt.id),
            "title": f"{apt.patient.full_name} ({apt.service_name})",
            "start": f"{apt.appointment_date.isoformat()}T{apt.start_time.strftime('%H:%M:%S')}",
            "end": f"{apt.appointment_date.isoformat()}T{apt.end_time.strftime('%H:%M:%S')}",
            "color": APPOINTMENT_COLORS.get(apt.status, "#2F6BFF"),
            "url": f"/appointments/{apt.id}/edit/",
        })
    return JsonResponse(events, safe=False)


@login_required
def appointment_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "يرجى تسجيل الدخول بحساب عيادة لحجز موعد.")
        return redirect("appointments:list")

    form = AppointmentForm(request.POST or None, clinic=clinic)
    if request.method == "POST" and form.is_valid():
        apt = form.save(commit=False)
        apt.clinic = clinic
        apt.created_by = request.user
        # فحص تعارض موعد الطبيب
        conflict = Appointment.objects.filter(
            clinic=clinic,
            doctor=apt.doctor,
            appointment_date=apt.appointment_date,
            status__in=[AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED, AppointmentStatus.WAITING, AppointmentStatus.IN_CHAIR],
            start_time__lt=apt.end_time,
            end_time__gt=apt.start_time,
        ).exists() if apt.doctor else False
        if conflict:
            messages.error(request, "يوجد تعارض في وقت الطبيب المختار. اختر وقتاً آخر.")
        else:
            apt.save()
            messages.success(request, "تم حجز الموعد بنجاح.")
            return redirect("appointments:list")

    return render(request, "appointments/form.html", {
        **_ctx(request, "appointments"),
        "form": form,
        "page_heading": "حجز موعد جديد",
    })


@login_required
def appointment_edit(request, apt_id):
    apt = get_object_or_404(scope_qs(Appointment.objects.all(), request.user), id=apt_id)
    form = AppointmentForm(request.POST or None, instance=apt, clinic=apt.clinic)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "تم تحديث الموعد بنجاح.")
        return redirect("appointments:list")

    return render(request, "appointments/form.html", {
        **_ctx(request, "appointments"),
        "form": form,
        "appointment": apt,
        "page_heading": f"تعديل موعد: {apt.patient.full_name}",
    })


@login_required
def waiting_list_view(request):
    today = timezone.localdate()
    qs = scope_qs(Appointment.objects.select_related("patient", "doctor"), request.user).filter(
        appointment_date=today,
        status__in=[
            AppointmentStatus.CONFIRMED,
            AppointmentStatus.ARRIVED,
            AppointmentStatus.WAITING,
            AppointmentStatus.IN_CHAIR,
            AppointmentStatus.COMPLETED,
        ],
    ).order_by("start_time")

    return render(request, "appointments/waiting_list.html", {
        **_ctx(request, "waiting_list"),
        "appointments": qs,
        "today": today,
    })


@login_required
@require_POST
def update_appointment_status(request, apt_id):
    apt = get_object_or_404(scope_qs(Appointment.objects.all(), request.user), id=apt_id)
    new_status = request.POST.get("status", "")
    if new_status in AppointmentStatus.values:
        apt.status = new_status
        if new_status in {AppointmentStatus.ARRIVED, AppointmentStatus.WAITING} and not apt.arrived_at:
            apt.arrived_at = timezone.now()
        apt.updated_by = request.user
        apt.save()
        messages.success(request, f"تم تغيير حالة الموعد إلى: {apt.get_status_display()}")
    next_url = request.POST.get("next") or "appointments:waiting_list"
    return redirect(next_url)


def online_booking_view(request, clinic_slug):
    """صفحة الحجز الإلكتروني العامة الخاصة بكل عيادة."""
    clinic = get_object_or_404(Clinic, clinic_slug=clinic_slug, status="ACTIVE")
    success = False
    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        service_name = request.POST.get("service_name", "معاينة").strip()
        apt_date = request.POST.get("appointment_date")
        start_time = request.POST.get("start_time", "10:00")
        if full_name and phone and apt_date:
            parts = full_name.split(" ", 1)
            patient, _ = Patient.objects.get_or_create(
                clinic=clinic,
                phone=phone,
                defaults={"first_name": parts[0], "last_name": parts[1] if len(parts) > 1 else ""},
            )
            h, m = map(int, start_time.split(":")[:2])
            end_h = min(23, h + (1 if m >= 30 else 0))
            end_m = (m + 30) % 60
            Appointment.objects.create(
                clinic=clinic,
                patient=patient,
                service_name=service_name,
                appointment_date=apt_date,
                start_time=f"{h:02d}:{m:02d}",
                end_time=f"{end_h:02d}:{end_m:02d}",
                status=AppointmentStatus.PENDING,
                notes="حجز إلكتروني من موقع العيادة",
            )
            success = True

    return render(request, "appointments/online_book.html", {
        "clinic": clinic,
        "success": success,
    })
