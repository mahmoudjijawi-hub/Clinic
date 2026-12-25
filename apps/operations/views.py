from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.common.tenant_utils import get_active_clinic, scope_qs
from apps.patients.models import Patient
from .models import Equipment, InventoryItem, LabOrder, SterilizationCycle, StockMovement, Supplier


def _ctx(request, nav):
    clinic = get_active_clinic(request.user)
    return {"active_nav": nav, "current_clinic": clinic, "current_subscription": clinic.current_subscription if clinic else None}


@login_required
def inventory_list(request):
    clinic = get_active_clinic(request.user)
    items = scope_qs(InventoryItem.objects.select_related("supplier"), request.user)
    suppliers = scope_qs(Supplier.objects.all(), request.user)
    if request.method == "POST":
        if not clinic:
            messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
            return redirect("operations:inventory_list")
        action = request.POST.get("action", "create")
        if action == "movement":
            item = get_object_or_404(items, id=request.POST.get("item_id"))
            m_type = request.POST.get("movement_type", "IN")
            qty = int(request.POST.get("quantity") or 0)
            if qty > 0:
                if m_type == "IN":
                    item.quantity += qty
                elif m_type == "OUT":
                    item.quantity = max(0, item.quantity - qty)
                else:
                    item.quantity = qty
                item.save(update_fields=["quantity", "updated_at"])
                StockMovement.objects.create(clinic=clinic, item=item, movement_type=m_type, quantity=qty, notes=request.POST.get("notes", ""), created_by=request.user)
                messages.success(request, "تم تسجيل حركة المخزون وتحديث الكمية بنجاح.")
        else:
            qty = int(request.POST.get("quantity") or 0)
            item = InventoryItem.objects.create(
                clinic=clinic,
                name=request.POST.get("name", "").strip(),
                sku=request.POST.get("sku", "").strip(),
                category=request.POST.get("category", "مواد طبية").strip(),
                quantity=qty,
                unit=request.POST.get("unit", "قطعة").strip(),
                min_quantity=int(request.POST.get("min_quantity") or 5),
                purchase_price=Decimal(request.POST.get("purchase_price") or "0"),
                expiry_date=request.POST.get("expiry_date") or None,
                supplier=suppliers.filter(id=request.POST.get("supplier")).first() if request.POST.get("supplier") else None,
                created_by=request.user,
            )
            if qty > 0:
                StockMovement.objects.create(clinic=clinic, item=item, movement_type="IN", quantity=qty, notes="رصيد افتتاحي", created_by=request.user)
            messages.success(request, "تمت إضافة المادة إلى المخزون.")
        return redirect("operations:inventory_list")
    return render(request, "operations/inventory.html", {**_ctx(request, "inventory"), "items": items, "suppliers": suppliers})


@login_required
def lab_list(request):
    clinic = get_active_clinic(request.user)
    orders = scope_qs(LabOrder.objects.select_related("patient"), request.user)
    patients = scope_qs(Patient.objects.all(), request.user)
    if request.method == "POST":
        if not clinic:
            messages.error(request, "سجّل الدخول بحساب عيادة أولاً.")
            return redirect("operations:lab_list")
        if request.POST.get("action") == "status":
            order = get_object_or_404(orders, id=request.POST.get("order_id"))
            order.status = request.POST.get("status", order.status)
            order.save(update_fields=["status", "updated_at"])
            messages.success(request, "تم تحديث حالة طلب المختبر.")
        else:
            patient = get_object_or_404(patients, id=request.POST.get("patient"))
            LabOrder.objects.create(
                clinic=clinic,
                lab_name=request.POST.get("lab_name", "").strip(),
                patient=patient,
                tooth_number=request.POST.get("tooth_number", "").strip(),
                work_type=request.POST.get("work_type", "").strip(),
                shade=request.POST.get("shade", "").strip(),
                cost=Decimal(request.POST.get("cost") or "0"),
                due_date=request.POST.get("due_date") or None,
                created_by=request.user,
            )
            messages.success(request, "تم إنشاء طلب المختبر بنجاح.")
        return redirect("operations:lab_list")
    return render(request, "operations/labs.html", {**_ctx(request, "labs"), "orders": orders, "patients": patients, "statuses": LabOrder.STATUS_CHOICES})


@login_required
def supplier_list(request):
    clinic = get_active_clinic(request.user)
    suppliers = scope_qs(Supplier.objects.all(), request.user)
    if request.method == "POST" and clinic:
        Supplier.objects.create(
            clinic=clinic,
            name=request.POST.get("name", "").strip(),
            phone=request.POST.get("phone", "").strip(),
            email=request.POST.get("email", "").strip(),
            address=request.POST.get("address", "").strip(),
            balance=Decimal(request.POST.get("balance") or "0"),
            created_by=request.user,
        )
        messages.success(request, "تمت إضافة المورد بنجاح.")
        return redirect("operations:supplier_list")
    return render(request, "operations/suppliers.html", {**_ctx(request, "suppliers"), "suppliers": suppliers})


@login_required
def equipment_list(request):
    clinic = get_active_clinic(request.user)
    items = scope_qs(Equipment.objects.all(), request.user)
    if request.method == "POST" and clinic:
        Equipment.objects.create(
            clinic=clinic,
            name=request.POST.get("name", "").strip(),
            kind=request.POST.get("kind", "CHAIR"),
            serial_number=request.POST.get("serial_number", "").strip(),
            location=request.POST.get("location", "").strip(),
            next_maintenance=request.POST.get("next_maintenance") or None,
            status=request.POST.get("status", "ACTIVE"),
            created_by=request.user,
        )
        messages.success(request, "تم تسجيل الكرسي / الجهاز بنجاح.")
        return redirect("operations:equipment_list")
    return render(request, "operations/equipment.html", {**_ctx(request, "equipment"), "items": items})


@login_required
def sterilization_list(request):
    clinic = get_active_clinic(request.user)
    cycles = scope_qs(SterilizationCycle.objects.all(), request.user).order_by("-cycle_date")
    if request.method == "POST" and clinic:
        SterilizationCycle.objects.create(
            clinic=clinic,
            cycle_number=request.POST.get("cycle_number", "").strip(),
            device_name=request.POST.get("device_name", "").strip(),
            indicator_result=request.POST.get("indicator_result", "ناجح (PASS)").strip(),
            room_cleaned="room_cleaned" in request.POST,
            notes=request.POST.get("notes", "").strip(),
            created_by=request.user,
        )
        messages.success(request, "تم توثيق دورة التعقيم بنجاح.")
        return redirect("operations:sterilization_list")
    return render(request, "operations/sterilization.html", {**_ctx(request, "sterilization"), "cycles": cycles})
