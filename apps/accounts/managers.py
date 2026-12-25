"""مدير إنشاء المستخدمين المخصص بالبريد الإلكتروني."""
from django.contrib.auth.base_user import BaseUserManager


class CustomUserManager(BaseUserManager):
    """إنشاء مستخدم عادي أو Super Admin بالاعتماد على البريد الإلكتروني."""

    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("البريد الإلكتروني مطلوب.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", "SUPER_ADMIN")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("يجب أن يكون Superuser مفعّل is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("يجب أن يكون Superuser مفعّل is_superuser=True.")

        return self.create_user(email, password, **extra_fields)
