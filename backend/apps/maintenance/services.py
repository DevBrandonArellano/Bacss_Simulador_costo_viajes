"""Actual average maintenance cost/km for a vehicle (section 36), computed
the same way real fuel consumption is (section 48-49): from the vehicle's
own history, not just catalog defaults — total cost of every recorded
service divided by the odometer span the records cover."""
from decimal import Decimal

from django.db.models import Max, Min, Sum

from engine.precision import quantize_cost_per_km, quantize_money
from engine.trip import calculate_cost_per_km


def maintenance_cost_per_km(vehicle) -> dict:
    from .models import MaintenanceRecord

    aggregates = MaintenanceRecord.objects.filter(vehicle=vehicle).aggregate(
        total_cost=Sum("cost"), min_km=Min("odometer_km"), max_km=Max("odometer_km")
    )
    total_cost = aggregates["total_cost"] or Decimal("0")
    min_km = aggregates["min_km"]
    max_km = aggregates["max_km"]

    if min_km is None or max_km is None or max_km <= min_km:
        return {
            "total_cost": str(quantize_money(total_cost)),
            "odometer_span_km": "0",
            "cost_per_km": None,
        }

    span = max_km - min_km
    cost_per_km = quantize_cost_per_km(calculate_cost_per_km(total_cost, span))

    return {
        "total_cost": str(quantize_money(total_cost)),
        "odometer_span_km": str(span),
        "cost_per_km": str(cost_per_km),
    }
