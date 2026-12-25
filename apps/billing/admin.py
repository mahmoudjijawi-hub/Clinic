from django.contrib import admin
from .models import Expense, Invoice, Payment, ServiceItem
admin.site.register(ServiceItem)
admin.site.register(Invoice)
admin.site.register(Payment)
admin.site.register(Expense)
