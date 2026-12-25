import csv
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.billing.models import Expense, Invoice, Payment
from apps.clinics.models import Clinic, ClinicStatus
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.operations.models import InventoryItem, LabOrder
from apps.patients.models import Patient
from apps.subscriptions.models import Subscription, SubscriptionPayment, SubscriptionStatus


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {"active_nav": nav, "current_clinic": clinic, "current_subscription": clinic.current_subscription if clinic else None}


@login_required
def reports_index(request):
    patients_count = scope_qs(Patient.objects.all(), request.user).count()
    appointments_count = scope_qs(Appointment.objects.all(), request.user).count()
    inv_totals = scope_qs(Invoice.objects.all(), request.user).aggregate(t=Sum("total_amount"), p=Sum("paid_amount"))
    total_invoiced = inv_totals["t"] or Decimal("0.00")
    total_collected = inv_totals["p"] or Decimal("0.00")
    total_expenses = scope_qs(Expense.objects.all(), request.user).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
    net_profit = total_collected - total_expenses
    debts = max(Decimal("0.00"), total_invoiced - total_collected)

    return render(request, "reports/index.html", {
        **_ctx(request, "reports"),
        "patients_count": patients_count,
        "appointments_count": appointments_count,
        "total_invoiced": total_invoiced,
        "total_collected": total_collected,
        "total_expenses": total_expenses,
        "net_profit": net_profit,
        "debts": debts,
    })


@login_required
def export_invoices_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8-sig")
    response["Content-Disposition"] = 'attachment; filename="invoices_report.csv"'
    writer = csv.writer(response)
    writer.writerow(["رقم الفاتورة", "المريض", "التاريخ", "الإجمالي", "المدفوع", "المتبقي", "الحالة"])
    for inv in scope_qs(Invoice.objects.select_related("patient"), request.user):
        writer.writerow([inv.invoice_number, inv.patient.full_name, inv.issue_date, inv.total_amount, inv.paid_amount, inv.remaining_amount, inv.get_status_display()])
    return response


@login_required
def notifications_center(request):
    today = timezone.localdate()
    clinic = get_active_clinic(request.user)
    alerts = []

    today_apts = scope_qs(Appointment.objects.all(), request.user).filter(appointment_date=today).count()
    if today_apts:
        alerts.append(("info", "calendar-days", f"لديك {today_apts} موعد مجدول اليوم", "راجع جدول المواعيد أو قائمة الانتظار."))

    low_items = scope_qs(InventoryItem.objects.all(), request.user).filter(quantity__lte=F("min_quantity"))
    for item in low_items[:10]:
        alerts.append(("warning", "package", f"مخزون منخفض: {item.name}", f"الكمية المتبقية {item.quantity} {item.unit} (الحد الأدنى {item.min_quantity})."))

    overdue_labs = [o for o in scope_qs(LabOrder.objects.all(), request.user) if o.is_overdue]
    for lab in overdue_labs[:10]:
        alerts.append(("danger", "flask-conical", f"طلب مختبر متأخر: {lab.work_type}", f"المختبر: {lab.lab_name} — تاريخ التسليم: {lab.due_date}."))

    if clinic and clinic.current_subscription:
        sub = clinic.current_subscription
        if (sub.end_date - today).days <= 7:
            alerts.append(("danger", "crown", f"الاشتراك ينتهي قريباً ({sub.end_date})", f"الباقة الحالية: {sub.plan.name}"))

    return render(request, "reports/notifications.html", {**_ctx(request, "notifications"), "alerts": alerts})


@login_required
def platform_admin_dashboard(request):
    """لوحة صاحب المنصة (Super Admin) — بدون أي بيانات طبية للمرضى."""
    if not request.user.is_super_admin:
        return redirect("dashboard:index")

    clinics = Clinic.objects.all().order_by("-created_at")
    subs = Subscription.objects.select_related("clinic", "plan")
    total_sub_revenue = SubscriptionPayment.objects.filter(is_approved=True).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")

    return render(request, "platform_admin/index.html", {
        **_ctx(request, "platform"),
        "clinics_total": clinics.count(),
        "clinics_active": clinics.filter(status=ClinicStatus.ACTIVE).count(),
        "clinics_suspended": clinics.filter(status=ClinicStatus.SUSPENDED).count(),
        "subs_expired": subs.filter(status=SubscriptionStatus.EXPIRED).count(),
        "users_total": User.objects.filter(is_deleted=False).count(),
        "total_sub_revenue": total_sub_revenue,
        "clinics": clinics[:30],
    })
