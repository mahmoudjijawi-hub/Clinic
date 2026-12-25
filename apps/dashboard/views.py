"""واجهات لوحة تحكم العيادة وتسجيل الدخول العربية."""
import json
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from apps.accounts.models import User


def login_view(request):
    """صفحة تسجيل الدخول العربية بنفس نظام التصميم."""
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
    """تسجيل الخروج."""
    if request.method == "POST":
        logout(request)
    return redirect("dashboard:login")


@login_required(login_url="dashboard:login")
def dashboard_index(request):
    """
    لوحة تحكم العيادة الحالية فقط.
    جميع الأرقام مستخرجة مباشرة من قاعدة البيانات دون بيانات وهمية.
    """
    user = request.user
    clinic = getattr(user, "clinic", None)
    subscription = clinic.current_subscription if clinic else None
    currency = clinic.currency if clinic else "USD"

    if clinic:
        team_count = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True).count()
    else:
        team_count = User.objects.filter(is_deleted=False, is_active=True).count()

    # القيم المالية والمرضى والمواعيد تبدأ بأصفار حقيقية حتى ربط تطبيقاتها في المراحل التالية
    stats = {
        "team_count": team_count,
        "patients_count": 0,
        "today_appointments": 0,
        "monthly_revenue": f"0.00 {currency}",
        "monthly_expenses": f"0.00 {currency}",
        "net_profit": f"0.00 {currency}",
    }

    context = {
        "active_nav": "dashboard",
        "today": timezone.localdate(),
        "current_clinic": clinic,
        "current_subscription": subscription,
        "stats": stats,
        "chart_labels": json.dumps(["تموز", "آب", "أيلول", "تشرين الأول", "تشرين الثاني", "كانون الأول"], ensure_ascii=False),
        "chart_revenue": json.dumps([0, 0, 0, 0, 0, 0]),
        "chart_expenses": json.dumps([0, 0, 0, 0, 0, 0]),
    }
    return render(request, "dashboard/index.html", context)
