from django.contrib import admin
from .models import ToothHistoryLog, ToothRecord

admin.site.register(ToothRecord)
admin.site.register(ToothHistoryLog)
