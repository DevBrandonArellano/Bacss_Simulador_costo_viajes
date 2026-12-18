from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.vehicles.models import Vehicle, VehicleConsumption


class Trip(models.Model):
    """A trip is distance + round-trip/frequency inputs (section 19) — never
    just a single total km, so the numbers stay auditable."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trips"
    )
    name = models.CharField(max_length=150, blank=True)
    date = models.DateField(default=timezone.localdate)
    origin = models.CharField(max_length=150, blank=True)
    destination = models.CharField(max_length=150, blank=True)
    one_way_km = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    round_trip = models.BooleanField(default=False)
    occurrences = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    total_distance_km = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    city_share_percent = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MaxValueValidator(100)],
        help_text="Perfil de uso (Fase 25): % del recorrido en ciudad; el "
        "resto es carretera. Null = sin especificar.",
    )
    selected_vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        help_text="The vehicle actually used for this trip (defaults to the "
        "cheapest one compared) — distinct from the other vehicles that "
        "were only compared for cost. Dashboards/charts aggregate on this.",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        indexes = [models.Index(fields=["owner", "date"])]

    def __str__(self) -> str:
        return self.name or f"{self.origin} -> {self.destination}"


class TripVehicleResult(models.Model):
    """One row per vehicle compared for a Trip (section 20) — consumption
    and fuel price are snapshotted here so a past trip's cost never
    changes retroactively (section 11)."""

    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="vehicle_results")
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.PROTECT, related_name="trip_results"
    )
    consumption_source = models.CharField(
        max_length=10, choices=VehicleConsumption.Source.choices
    )
    consumption_value = models.DecimalField(max_digits=10, decimal_places=4)
    consumption_unit = models.CharField(
        max_length=20, choices=VehicleConsumption.UNIT_CHOICES
    )
    fuel_price = models.ForeignKey(
        "fuel.FuelPrice",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trip_results",
    )
    price_per_unit_used = models.DecimalField(max_digits=10, decimal_places=4)
    fuel_required = models.DecimalField(max_digits=12, decimal_places=4)
    fuel_cost = models.DecimalField(max_digits=12, decimal_places=2)
    cost_per_km = models.DecimalField(max_digits=10, decimal_places=3)
    consumption_note = models.CharField(
        max_length=200,
        blank=True,
        help_text="Explica un respaldo de consumo (p. ej. se usó el mixto "
        "porque faltaba el de carretera).",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fuel_cost"]
        constraints = [
            models.UniqueConstraint(fields=["trip", "vehicle"], name="unique_trip_vehicle_result")
        ]

    def __str__(self) -> str:
        return f"{self.trip} - {self.vehicle} - {self.fuel_cost}"
