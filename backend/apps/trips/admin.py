from django.contrib import admin

from .models import Trip, TripVehicleResult


class TripVehicleResultInline(admin.TabularInline):
    model = TripVehicleResult
    extra = 0


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ["__str__", "owner", "date", "total_distance_km"]
    list_filter = ["round_trip"]
    search_fields = ["name", "origin", "destination"]
    inlines = [TripVehicleResultInline]
