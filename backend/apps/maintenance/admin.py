from django.contrib import admin

from .models import MaintenanceRecord, MaintenanceType


@admin.register(MaintenanceType)
class MaintenanceTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "default_interval_km", "is_active"]


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):
    list_display = ["vehicle", "maintenance_type", "service", "date", "odometer_km", "cost"]
    list_filter = ["maintenance_type"]
