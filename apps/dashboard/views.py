"""واجهات لوحة تحكم العيادة الحقيقية المرتبطة بجميع جداول النظام."""
import json
from decimal import Decimal
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.shortcuts import redirect, render
from django.utils import timezone
from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.billing.models import Expense, Invoice, Payment
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.operations.models import InventoryItem, LabOrder
from apps.patients.models import Patient


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")
    error = None
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        user = authenticate(request, email=email, password=password)
        if user and user.is_active and not user.is_deleted:
            login(request, user)
            return redirect("dashboard:index")
        error = "البريد الإلكتروني أو كلمة المرور غير صحيحة."
    return render(request, "accounts/login.html", {"error": error})


def logout_view(request):
    if request.method == "POST":
        logout(request)
    return redirect("dashboard:login")


@login_required(login_url="dashboard:login")
def dashboard_index(request):
    today = timezone.localdate()
    clinic = get_active_clinic(request.user)
    subscription = clinic.current_subscription if clinic else None
    currency = clinic.currency if clinic else "USD"

    team_count = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True).count() if clinic else User.objects.filter(is_deleted=False, is_active=True).count()
    patients_count = scope_qs(Patient.objects.all(), request.user).count()
    today_apts_qs = scope_qs(Appointment.objects.select_related("patient", "doctor"), request.user).filter(appointment_date=today).order_by("start_time")
    today_appointments = today_apts_qs.count()

    month_start = today.replace(day=1)
    rev_sum = scope_qs(Payment.objects.all(), request.user).filter(payment_date__gte=month_start).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
    exp_sum = scope_qs(Expense.objects.all(), request.user).filter(expense_date__gte=month_start).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
    net_profit = rev_sum - exp_sum

    low_stock_count = scope_qs(InventoryItem.objects.all(), request.user).filter(quantity__lte=F("min_quantity")).count()
    overdue_labs_count = sum(1 for o in scope_qs(LabOrder.objects.all(), request.user) if o.is_overdue)

    # نسب شريط الدخل والمصاريف
    max_bar = max(float(rev_sum), float(exp_sum), 1.0)
    rev_pct = int((float(rev_sum) / max_bar) * 100) if rev_sum else 0
    exp_pct = int((float(exp_sum) / max_bar) * 100) if exp_sum else 0

    # بيانات الرسم البياني لآخر 6 أشهر
    labels, rev_series, exp_series = [], [], []
    arabic_months = ["", "كانون2", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول", "تشرين1", "تشرين2", "كانون1"]
    y, m = today.year, today.month
    months_list = []
    for _ in range(6):
        months_list.append((y, m))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    months_list.reverse()
    for yr, mo in months_list:
        labels.append(arabic_months[mo])
        r = scope_qs(Payment.objects.all(), request.user).filter(payment_date__year=yr, payment_date__month=mo).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        e = scope_qs(Expense.objects.all(), request.user).filter(expense_date__year=yr, expense_date__month=mo).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        rev_series.append(float(r))
        exp_series.append(float(e))

    context = {
        "active_nav": "dashboard",
        "today": today,
        "current_clinic": clinic,
        "current_subscription": subscription,
        "stats": {
            "team_count": team_count,
            "patients_count": patients_count,
            "today_appointments": today_appointments,
            "monthly_revenue": f"{rev_sum:.2f} {currency}",
            "monthly_expenses": f"{exp_sum:.2f} {currency}",
            "net_profit": f"{net_profit:.2f} {currency}",
        },
        "rev_pct": rev_pct,
        "exp_pct": exp_pct,
        "today_appointments_list": today_apts_qs[:6],
        "low_stock_count": low_stock_count,
        "overdue_labs_count": overdue_labs_count,
        "chart_labels": json.dumps(labels, ensure_ascii=False),
        "chart_revenue": json.dumps(rev_series),
        "chart_expenses": json.dumps(exp_series),
    }
    return render(request, "dashboard/index.html", context)
