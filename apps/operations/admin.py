from django.contrib import admin
from .models import Equipment, InventoryItem, LabOrder, SterilizationCycle, StockMovement, Supplier
for m in (Supplier, InventoryItem, StockMovement, LabOrder, Equipment, SterilizationCycle):
    admin.site.register(m)
