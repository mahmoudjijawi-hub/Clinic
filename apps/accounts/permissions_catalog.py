"""كتالوج الصلاحيات الافتراضية القابلة للتخصيص لكل دور داخل كل عيادة."""
from .models import ClinicRolePermission, UserRole

# جميع الصلاحيات المتاحة للتخصيص مع مسمياتها العربية
PERMISSION_GROUPS = [
    (
        "المرضى والسجل الطبي",
        [
            ("patients.view", "عرض قائمة المرضى"),
            ("patients.create", "إضافة مريض جديد"),
            ("patients.edit", "تعديل بيانات المريض"),
            ("medical.view", "الاطلاع على التاريخ الطبي الحساس"),
            ("medical.edit", "تعديل التاريخ الطبي"),
            ("odontogram.edit", "تعديل خريطة الأسنان"),
        ],
    ),
    (
        "المواعيد وخطط العلاج",
        [
            ("appointments.view", "عرض المواعيد"),
            ("appointments.manage", "إضافة وتعديل وإلغاء المواعيد"),
            ("treatments.manage", "إدارة خطط العلاج والجلسات"),
            ("prescriptions.create", "إنشاء واعتماد الوصفات الطبية"),
        ],
    ),
    (
        "القسم المالي",
        [
            ("invoices.view", "عرض الفواتير"),
            ("invoices.create", "إنشاء الفواتير"),
            ("payments.create", "تسجيل المدفوعات"),
            ("expenses.manage", "إدارة المصاريف"),
            ("reports.view", "عرض التقارير المالية والتشغيلية"),
        ],
    ),
    (
        "المخزون والإدارة",
        [
            ("inventory.manage", "إدارة المخزون والموردين"),
            ("staff.manage", "إدارة الموظفين والصلاحيات"),
            ("settings.manage", "تعديل إعدادات العيادة"),
        ],
    ),
]

ALL_PERMISSION_CODES = [code for _, items in PERMISSION_GROUPS for code, _ in items]

# الأدوار القابلة للتخصيص من قبل صاحب العيادة
CUSTOMIZABLE_ROLES = [
    (UserRole.CLINIC_MANAGER, "مدير العيادة"),
    (UserRole.DENTIST, "طبيب أسنان"),
    (UserRole.RECEPTIONIST, "موظف استقبال"),
    (UserRole.ACCOUNTANT, "محاسب"),
    (UserRole.DENTAL_ASSISTANT, "مساعد طبيب أسنان"),
    (UserRole.INVENTORY_MANAGER, "مسؤول المخزون"),
]

# القيم الافتراضية لكل دور عند عدم وجود تخصيص صريح في قاعدة البيانات
DEFAULT_ROLE_PERMISSIONS = {
    UserRole.CLINIC_MANAGER: set(ALL_PERMISSION_CODES) - {"settings.manage"},
    UserRole.DENTIST: {
        "patients.view", "patients.create", "patients.edit",
        "medical.view", "medical.edit", "odontogram.edit",
        "appointments.view", "appointments.manage",
        "treatments.manage", "prescriptions.create", "invoices.view",
    },
    UserRole.RECEPTIONIST: {
        "patients.view", "patients.create", "patients.edit",
        "appointments.view", "appointments.manage",
        "invoices.view", "invoices.create", "payments.create",
    },
    UserRole.ACCOUNTANT: {
        "patients.view", "invoices.view", "invoices.create",
        "payments.create", "expenses.manage", "reports.view",
    },
    UserRole.DENTAL_ASSISTANT: {
        "patients.view", "medical.view", "appointments.view", "inventory.manage",
    },
    UserRole.INVENTORY_MANAGER: {
        "inventory.manage", "reports.view",
    },
}


def user_has_clinic_permission(user, permission_code: str) -> bool:
    """التحقق من صلاحية المستخدم داخل عيادته من جهة Backend."""
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser or user.role in {UserRole.SUPER_ADMIN, UserRole.CLINIC_OWNER}:
        return True
    if not user.clinic_id:
        return False

    custom = ClinicRolePermission.objects.filter(
        clinic_id=user.clinic_id,
        role=user.role,
        permission_code=permission_code,
    ).first()
    if custom is not None:
        return custom.is_allowed

    return permission_code in DEFAULT_ROLE_PERMISSIONS.get(user.role, set())
