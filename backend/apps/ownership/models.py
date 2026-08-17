from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Periodicity(models.TextChoices):
    MONTHLY = "monthly", "Mensual"
    ANNUAL = "annual", "Anual"
    ONE_TIME = "one_time", "Único"


class Insurance(models.Model):
    """Section 39."""

    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="insurances"
    )
    company = models.CharField(max_length=100)
    premium = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    periodicity = models.CharField(
        max_length=10, choices=Periodicity.choices, default=Periodicity.ANNUAL
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]
        indexes = [models.Index(fields=["vehicle", "start_date"])]

    def __str__(self) -> str:
        return f"{self.vehicle} - {self.company} ({self.premium})"


class Tax(models.Model):
    """Section 40: impuestos, matriculación, tasas y otros costos
    periódicos asociados al vehículo."""

    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="taxes"
    )
    name = models.CharField(max_length=100)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    periodicity = models.CharField(
        max_length=10, choices=Periodicity.choices, default=Periodicity.ANNUAL
    )
    paid_date = models.DateField()
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-paid_date"]
        indexes = [models.Index(fields=["vehicle", "paid_date"])]

    def __str__(self) -> str:
        return f"{self.vehicle} - {self.name} ({self.amount})"


class DepreciationRecord(models.Model):
    """Section 41: a snapshot of the vehicle's estimated value over time.
    No method (linear/other) is assumed — just the history of values a
    user (or later, a valuation provider) records."""

    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="depreciation_records"
    )
    date = models.DateField()
    estimated_value = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        indexes = [models.Index(fields=["vehicle", "date"])]

    def __str__(self) -> str:
        return f"{self.vehicle} - {self.date} ({self.estimated_value})"
