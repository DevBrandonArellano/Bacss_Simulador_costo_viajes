from django.contrib import admin

from .models import TripAdditionalCost


@admin.register(TripAdditionalCost)
class TripAdditionalCostAdmin(admin.ModelAdmin):
    list_display = ["trip", "category", "name", "amount", "created_at"]
    list_filter = ["category"]
