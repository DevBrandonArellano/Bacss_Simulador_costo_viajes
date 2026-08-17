from django.contrib import admin

from .models import Vehicle, VehicleConsumption, VehicleType


@admin.register(VehicleType)
class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "is_active"]


class VehicleConsumptionInline(admin.TabularInline):
    model = VehicleConsumption
    extra = 0


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "make", "model", "fuel_type", "current_odometer_km"]
    list_filter = ["fuel_type", "vehicle_type"]
    search_fields = ["name", "make", "model", "plate", "vin"]
    inlines = [VehicleConsumptionInline]
