from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class MaintenanceType(models.Model):
    """Extensible catalog (mirrors VehicleType/FuelType — section 9/10):
    aceite, neumáticos, frenos, etc. `default_interval_km` backs the
    budgeted cost/km estimate (section 36); a record can still be logged
    without a catalog type via free-text `service`."""

    code = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=50)
    default_interval_km = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class MaintenanceRecord(models.Model):
    """Actual maintenance history for a vehicle (section 37)."""

    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="maintenance_records"
    )
    maintenance_type = models.ForeignKey(
        MaintenanceType,
        on_delete=models.PROTECT,
        related_name="records",
        null=True,
        blank=True,
    )
    service = models.CharField(
        max_length=150,
        blank=True,
        help_text="Free-text description, used when no catalog type fits.",
    )
    date = models.DateField()
    odometer_km = models.DecimalField(
        max_digits=10, decimal_places=1, validators=[MinValueValidator(Decimal("0"))]
    )
    workshop = models.CharField(max_length=100, blank=True)
    cost = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    parts_cost = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0"))],
    )
    labor_cost = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0"))],
    )
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-odometer_km"]
        indexes = [models.Index(fields=["vehicle", "date"])]

    def __str__(self) -> str:
        label = self.maintenance_type.name if self.maintenance_type else self.service
        return f"{self.vehicle} - {label} - {self.cost}"
