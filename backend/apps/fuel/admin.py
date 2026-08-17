from django.contrib import admin

from .models import FuelLog, FuelPrice, FuelType


@admin.register(FuelType)
class FuelTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "energy_type", "is_active"]
    list_filter = ["energy_type", "is_active"]


@admin.register(FuelPrice)
class FuelPriceAdmin(admin.ModelAdmin):
    list_display = ["owner", "fuel_type", "price_per_unit", "valid_from"]
    list_filter = ["fuel_type"]


@admin.register(FuelLog)
class FuelLogAdmin(admin.ModelAdmin):
    list_display = ["vehicle", "date", "odometer_km", "liters", "total_cost", "full_tank"]
    list_filter = ["full_tank"]
