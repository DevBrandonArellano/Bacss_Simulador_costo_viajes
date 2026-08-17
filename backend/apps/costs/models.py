from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class TripAdditionalCost(models.Model):
    """Extra out-of-pocket costs for a trip beyond fuel (sections 32-34):
    tolls, parking, and anything else the user wants to track. A single
    categorized model instead of separate Toll/ParkingCost tables — same
    shape (name, amount, notes) for all three, so the direct-cost sum
    (section 34) is one query instead of three (section 100: no dupliques
    lógica)."""

    class Category(models.TextChoices):
        TOLL = "toll", "Peaje"
        PARKING = "parking", "Parqueadero"
        OTHER = "other", "Otro"

    trip = models.ForeignKey(
        "trips.Trip", on_delete=models.CASCADE, related_name="additional_costs"
    )
    category = models.CharField(max_length=10, choices=Category.choices)
    name = models.CharField(max_length=100, blank=True)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["trip", "category"])]

    def __str__(self) -> str:
        return f"{self.trip} - {self.get_category_display()} - {self.amount}"
