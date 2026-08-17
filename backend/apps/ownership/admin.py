from django.contrib import admin

from .models import DepreciationRecord, Insurance, Tax


@admin.register(Insurance)
class InsuranceAdmin(admin.ModelAdmin):
    list_display = ["vehicle", "company", "premium", "periodicity", "start_date", "end_date"]


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ["vehicle", "name", "amount", "periodicity", "paid_date"]


@admin.register(DepreciationRecord)
class DepreciationRecordAdmin(admin.ModelAdmin):
    list_display = ["vehicle", "date", "estimated_value"]
