from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from apps.accounts.models import User
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.patients.models import Patient
from .models import Expense, Invoice, InvoiceStatus, Payment, ServiceItem


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {"active_nav": nav, "current_clinic": clinic, "current_subscription": clinic.current_subscription if clinic else None}


@login_required
def service_list(request):
    clinic = get_active_clinic(request.user)
    services = scope_qs(ServiceItem.objects.all(), request.user)
    if request.method == "POST":
        if not clinic:
            messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
            return redirect("billing:service_list")
        ServiceItem.objects.create(
            clinic=clinic,
            name=request.POST.get("name", "").strip(),
            code=request.POST.get("code", "").strip(),
            category=request.POST.get("category", "عام").strip(),
            price=Decimal(request.POST.get("price") or "0"),
            duration_minutes=int(request.POST.get("duration_minutes") or 30),
            created_by=request.user,
        )
        messages.success(request, "تمت إضافة الخدمة بنجاح.")
        return redirect("billing:service_list")
    return render(request, "billing/services.html", {**_ctx(request, "services"), "services": services})


@login_required
def invoice_list(request):
    invoices = scope_qs(Invoice.objects.select_related("patient", "doctor"), request.user)
    totals = invoices.aggregate(t=Sum("total_amount"), p=Sum("paid_amount"))
    total_amt = totals["t"] or Decimal("0.00")
    paid_amt = totals["p"] or Decimal("0.00")
    return render(request, "billing/invoices.html", {
        **_ctx(request, "invoices"),
        "invoices": invoices,
        "total_amount": total_amt,
        "paid_amount": paid_amt,
        "remaining_amount": max(Decimal("0.00"), total_amt - paid_amt),
    })


@login_required
def invoice_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
        return redirect("billing:invoice_list")
    patients = Patient.objects.filter(clinic=clinic, is_deleted=False)
    doctors = User.objects.filter(clinic=clinic, is_deleted=False, is_active=True)
    services = ServiceItem.objects.filter(clinic=clinic, is_deleted=False)

    if request.method == "POST":
        patient = get_object_or_404(patients, id=request.POST.get("patient"))
        doctor = doctors.filter(id=request.POST.get("doctor")).first() if request.POST.get("doctor") else None
        inv = Invoice.objects.create(
            clinic=clinic,
            patient=patient,
            doctor=doctor,
            description=request.POST.get("description", "خدمات علاجية").strip(),
            subtotal=Decimal(request.POST.get("subtotal") or "0"),
            discount=Decimal(request.POST.get("discount") or "0"),
            notes=request.POST.get("notes", "").strip(),
            status=InvoiceStatus.UNPAID,
            created_by=request.user,
        )
        messages.success(request, f"تم إصدار الفاتورة {inv.invoice_number} بنجاح.")
        return redirect("billing:invoice_detail", invoice_id=inv.id)

    return render(request, "billing/invoice_form.html", {
        **_ctx(request, "invoices"),
        "patients": patients,
        "doctors": doctors,
        "services": services,
    })


@login_required
def invoice_detail(request, invoice_id):
    inv = get_object_or_404(scope_qs(Invoice.objects.select_related("patient", "doctor", "clinic"), request.user), id=invoice_id)
    return render(request, "billing/invoice_detail.html", {**_ctx(request, "invoices"), "invoice": inv, "payments": inv.payments.all()})


@login_required
def payment_list(request):
    payments = scope_qs(Payment.objects.select_related("invoice", "patient"), request.user)
    total_paid = payments.aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
    return render(request, "billing/payments.html", {**_ctx(request, "payments"), "payments": payments, "total_paid": total_paid})


@login_required
def payment_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
        return redirect("billing:payment_list")
    invoices = Invoice.objects.filter(clinic=clinic, is_deleted=False).exclude(status=InvoiceStatus.CANCELLED).select_related("patient")

    if request.method == "POST":
        inv = get_object_or_404(invoices, id=request.POST.get("invoice"))
        amount = Decimal(request.POST.get("amount") or "0")
        if amount <= 0:
            messages.error(request, "يجب أن يكون مبلغ الدفعة أكبر من صفر.")
        else:
            Payment.objects.create(
                clinic=clinic,
                invoice=inv,
                patient=inv.patient,
                amount=amount,
                payment_method=request.POST.get("payment_method", "CASH"),
                notes=request.POST.get("notes", "").strip(),
                created_by=request.user,
            )
            messages.success(request, f"تم تسجيل دفعة بقيمة {amount} للفاتورة {inv.invoice_number}.")
            return redirect("billing:invoice_detail", invoice_id=inv.id)

    return render(request, "billing/payment_form.html", {
        **_ctx(request, "payments"),
        "invoices": invoices,
        "methods": Payment.METHOD_CHOICES,
        "selected_invoice": request.GET.get("invoice", ""),
    })


@login_required
def expense_list(request):
    expenses = scope_qs(Expense.objects.all(), request.user)
    total = expenses.aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
    return render(request, "billing/expenses.html", {**_ctx(request, "expenses"), "expenses": expenses, "total_expenses": total})


@login_required
def expense_create(request):
    clinic = get_active_clinic(request.user)
    if not clinic:
        messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
        return redirect("billing:expense_list")
    if request.method == "POST":
        Expense.objects.create(
            clinic=clinic,
            category=request.POST.get("category", "OTHER"),
            title=request.POST.get("title", "").strip(),
            amount=Decimal(request.POST.get("amount") or "0"),
            payment_method=request.POST.get("payment_method", "نقدي").strip(),
            notes=request.POST.get("notes", "").strip(),
            created_by=request.user,
        )
        messages.success(request, "تم تسجيل المصروف بنجاح.")
        return redirect("billing:expense_list")

    return render(request, "billing/expense_form.html", {**_ctx(request, "expenses"), "categories": Expense.CATEGORY_CHOICES})
