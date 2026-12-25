# نظام إدارة عيادات الأسنان (Dental Clinic Management SaaS)

**المرحلة الأولى:** تأسيس المشروع، إعداد Django 5.2 LTS و PostgreSQL، بناء طبقة العزل متعدد العيادات (Multi-Tenant)، ونماذج `common` و `clinics` و `accounts` و `subscriptions`.

## المتطلبات
- Python 3.11+ (يفضل 3.12)
- PostgreSQL 16+
- Redis 7+
- أو Docker & Docker Compose

## التشغيل المحلي داخل VS Code

1. افتح مجلد المشروع داخل VS Code.
2. أنشئ بيئة افتراضية وفعّلها:
   ```bash
   python -m venv .venv
   # على Windows:
   .venv\Scripts\activate
   # على Linux/macOS:
   source .venv/bin/activate
   ```
3. ثبّت المكتبات:
   ```bash
   pip install -r requirements.txt
   ```
4. انسخ ملف البيئة وعدّل بيانات PostgreSQL:
   ```bash
   cp .env.example .env
   ```
5. أنشئ الترحيلات ونفّذها:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
6. أنشئ حساب مدير المنصة (Super Admin):
   ```bash
   python manage.py createsuperuser
   ```
7. شغّل الخادم:
   ```bash
   python manage.py runserver
   ```
8. شغّل الاختبارات:
   ```bash
   pytest
   ```

## التشغيل عبر Docker Compose

```bash
cp .env.example .env
docker compose up --build
```
وفي طرفية أخرى لتطبيق الترحيلات:
```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

## توثيق API (Swagger / OpenAPI)
بعد تشغيل الخادم، افتح:
- `/api/docs/`
- `/api/schema/`
