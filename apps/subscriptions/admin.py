from django.contrib import admin
from .models import Plan, Subscription, SubscriptionPayment


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "monthly_price", "yearly_price", "max_users", "max_doctors", "is_active")
    search_fields = ("name", "code")
    list_filter = ("is_active",)


class SubscriptionPaymentInline(admin.TabularInline):
    model = SubscriptionPayment
    extra = 0
    readonly_fields = ("paid_at",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("clinic", "plan", "billing_cycle", "status", "start_date", "end_date")
    list_filter = ("status", "billing_cycle", "plan")
    search_fields = ("clinic__clinic_name",)
    inlines = [SubscriptionPaymentInline]
