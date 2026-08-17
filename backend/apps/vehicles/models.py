from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from engine.types import ConsumptionUnit


class VehicleType(models.Model):
    """Extensible catalog (section 9) — Automóvil/SUV/Camioneta/... today,
    Bus/Eléctrico/Híbrido/Otro later, without a schema change."""

    code = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Vehicle(models.Model):
    class Transmission(models.TextChoices):
        MANUAL = "manual", "Manual"
        AUTOMATIC = "automatic", "Automática"

    class Drivetrain(models.TextChoices):
        FWD = "fwd", "Tracción delantera"
        RWD = "rwd", "Tracción trasera"
        AWD = "awd", "Tracción integral (AWD)"
        FOUR_WD = "4wd", "Tracción 4x4"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vehicles"
    )
    name = models.CharField(max_length=100)
    make = models.CharField(max_length=50, blank=True)
    model = models.CharField(max_length=50, blank=True)
    year = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )
    version = models.CharField(max_length=50, blank=True)
    vehicle_type = models.ForeignKey(
        VehicleType,
        on_delete=models.PROTECT,
        related_name="vehicles",
        null=True,
        blank=True,
    )
    plate = models.CharField(max_length=20, blank=True)
    vin = models.CharField(max_length=32, blank=True)
    engine_displacement_l = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.1"))],
    )
    cylinders = models.PositiveSmallIntegerField(null=True, blank=True)
    transmission = models.CharField(max_length=10, choices=Transmission.choices, blank=True)
    drivetrain = models.CharField(max_length=4, choices=Drivetrain.choices, blank=True)
    fuel_type = models.ForeignKey(
        "fuel.FuelType", on_delete=models.PROTECT, related_name="vehicles"
    )
    tank_capacity_l = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    current_odometer_km = models.DecimalField(
        max_digits=10, decimal_places=1, default=0, validators=[MinValueValidator(Decimal("0"))]
    )
    acquisition_date = models.DateField(null=True, blank=True)
    purchase_price = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0"))]
    )
    estimated_current_value = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0"))]
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["owner", "created_at"])]

    def __str__(self) -> str:
        return self.name


class VehicleConsumption(models.Model):
    """Kept as its own table from day one (section 23) so official/real/
    custom readings and urban/highway/mixed scenarios can accumulate per
    vehicle without a disruptive migration later."""

    class Source(models.TextChoices):
        OFFICIAL = "official", "Oficial (fabricante)"
        REAL = "real", "Real (calculado)"
        CUSTOM = "custom", "Personalizado"

    class Scenario(models.TextChoices):
        URBAN = "urban", "Urbano"
        HIGHWAY = "highway", "Carretera"
        MIXED = "mixed", "Mixto"

    UNIT_CHOICES = [
        (ConsumptionUnit.KM_PER_LITER.value, "km/L"),
        (ConsumptionUnit.LITERS_PER_100KM.value, "L/100km"),
        (ConsumptionUnit.MPG.value, "mpg"),
        (ConsumptionUnit.KM_PER_KWH.value, "km/kWh"),
        (ConsumptionUnit.KWH_PER_100KM.value, "kWh/100km"),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="consumptions")
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.OFFICIAL)
    scenario = models.CharField(max_length=10, choices=Scenario.choices, blank=True)
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES)
    value = models.DecimalField(
        max_digits=10, decimal_places=4, validators=[MinValueValidator(Decimal("0.0001"))]
    )
    is_computed = models.BooleanField(
        default=False,
        help_text="True for entries auto-generated from FuelLog full-tank "
        "intervals (section 48) — lets a recompute regenerate only these "
        "without touching consumption the user entered manually.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.vehicle} - {self.source} ({self.value} {self.unit})"
