"""الإعدادات المشتركة لجميع بيئات تشغيل نظام إدارة عيادات الأسنان."""
from pathlib import Path
from decouple import config

# المسار الجذري للمشروع
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# المفتاح السري يُقرأ من متغيرات البيئة فقط
SECRET_KEY = config("SECRET_KEY", default="unsafe-dev-only-secret-key-change-me")

# التطبيقات الأساسية
DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "django_filters",
    "corsheaders",
    "drf_spectacular",
    "django_celery_beat",
]

LOCAL_APPS = [
    "apps.common.apps.CommonConfig",
    "apps.accounts.apps.AccountsConfig",
    "apps.clinics.apps.ClinicsConfig",
    "apps.subscriptions.apps.SubscriptionsConfig",
    "apps.dashboard.apps.DashboardConfig",
    "apps.patients.apps.PatientsConfig",
    "apps.odontogram.apps.OdontogramConfig",
    "apps.appointments.apps.AppointmentsConfig",
    "apps.treatments.apps.TreatmentsConfig",
    "apps.clinical.apps.ClinicalConfig",
    "apps.billing.apps.BillingConfig",
    "apps.operations.apps.OperationsConfig",
    "apps.reports.apps.ReportsConfig",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # ربط العيادة والمستخدم الحالي بكل طلب لعزل البيانات وتتبع التعديلات
    "apps.common.middleware.CurrentRequestContextMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# نموذج المستخدم المخصص
AUTH_USER_MODEL = "accounts.User"

# التحقق من قوة كلمات المرور
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# اللغة والمنطقة الزمنية
LANGUAGE_CODE = "ar"
LANGUAGES = [
    ("ar", "العربية"),
    ("en", "English"),
]
TIME_ZONE = "Asia/Damascus"
USE_I18N = True
USE_TZ = True

# الملفات الثابتة والوسائط
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# نوع المفتاح الافتراضي
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# إعدادات Django REST Framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.common.responses.custom_exception_handler",
}

# إعدادات OpenAPI / Swagger
SPECTACULAR_SETTINGS = {
    "TITLE": "Dental Clinic Management SaaS API",
    "DESCRIPTION": "واجهة برمجة التطبيقات لنظام إدارة عيادات الأسنان متعدد العيادات",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# إعدادات Celery و Redis
CELERY_BROKER_URL = config("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = config("CELERY_RESULT_BACKEND", default="redis://localhost:6379/1")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE

# حدود رفع الملفات الطبية
MAX_IMAGE_UPLOAD_MB = 5
MAX_MEDICAL_FILE_UPLOAD_MB = 15
ALLOWED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png"]
ALLOWED_MEDICAL_FILE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".pdf"]

# مسارات تسجيل الدخول الافتراضية
LOGIN_URL = "dashboard:login"
LOGIN_REDIRECT_URL = "dashboard:index"
