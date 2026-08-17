from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class FuelType(models.Model):
    """Independent fuel/energy catalog (section 10) — never hardcoded
    into Vehicle, so electric/hybrid/etc. can be added without touching
    the vehicle model."""

    class EnergyType(models.TextChoices):
        LIQUID = "liquid", "Combustible líquido"
        ELECTRIC = "electric", "Electricidad"
        HYBRID = "hybrid", "Híbrido"

    code = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=50)
    energy_type = models.CharField(
        max_length=10, choices=EnergyType.choices, default=EnergyType.LIQUID
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class FuelPriceQuerySet(models.QuerySet):
    def current_for(self, owner, fuel_type, at_date=None):
        """Latest price on or before `at_date` (today by default) — the
        price a trip created "now" should use (section 11)."""
        at_date = at_date or timezone.localdate()
        return (
            self.filter(owner=owner, fuel_type=fuel_type, valid_from__lte=at_date)
            .order_by("-valid_from", "-created_at")
            .first()
        )


class FuelPrice(models.Model):
    """Per-user price history for a fuel type (section 11). A trip
    calculated "now" always uses the latest entry with `valid_from` on or
    before today; once calculated, the price is snapshotted onto the
    trip's result so past trips never change cost retroactively."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="fuel_prices"
    )
    fuel_type = models.ForeignKey(FuelType, on_delete=models.PROTECT, related_name="prices")
    price_per_unit = models.DecimalField(
        max_digits=10, decimal_places=4, validators=[MinValueValidator(Decimal("0"))]
    )
    valid_from = models.DateField(default=timezone.localdate)
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = FuelPriceQuerySet.as_manager()

    class Meta:
        ordering = ["-valid_from", "-created_at"]
        indexes = [models.Index(fields=["owner", "fuel_type", "valid_from"])]

    def __str__(self) -> str:
        return f"{self.fuel_type} - {self.price_per_unit} ({self.valid_from})"


class FuelLog(models.Model):
    """A fuel purchase (section 47). Consecutive full-tank entries are used
    to compute real-world consumption (section 48), stored back onto
    VehicleConsumption with source=REAL."""

    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="fuel_logs"
    )
    date = models.DateField(default=timezone.localdate)
    odometer_km = models.DecimalField(
        max_digits=10, decimal_places=1, validators=[MinValueValidator(Decimal("0"))]
    )
    liters = models.DecimalField(
        max_digits=10, decimal_places=3, validators=[MinValueValidator(Decimal("0.001"))]
    )
    price_per_liter = models.DecimalField(
        max_digits=10, decimal_places=4, validators=[MinValueValidator(Decimal("0"))]
    )
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    station = models.CharField(max_length=100, blank=True)
    full_tank = models.BooleanField(default=True)
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-odometer_km"]
        indexes = [models.Index(fields=["vehicle", "date"])]

    def __str__(self) -> str:
        return f"{self.vehicle} - {self.date} ({self.liters} L)"

    def save(self, *args, **kwargs):
        from engine.fuel import calculate_fuel_cost
        from engine.precision import quantize_money

        self.total_cost = quantize_money(calculate_fuel_cost(self.liters, self.price_per_liter))
        super().save(*args, **kwargs)
