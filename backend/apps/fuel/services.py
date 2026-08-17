"""Real-consumption computation from fuel logs (section 48).

Uses the two most recent full-tank fill-ups: the distance between their
odometer readings divided by all liters purchased in between gives the
real km/L for that interval. Only one auto-computed entry is kept per
vehicle (the latest interval) — historical trend analysis over raw
FuelLog rows is a separate, later concern (section 49-50)."""
from decimal import Decimal

from django.db.models import Sum

from apps.vehicles.models import VehicleConsumption
from engine.precision import quantize_consumption
from engine.types import ConsumptionUnit


def recompute_real_consumption(vehicle) -> VehicleConsumption | None:
    from .models import FuelLog

    VehicleConsumption.objects.filter(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    ).delete()

    full_tank_logs = list(
        FuelLog.objects.filter(vehicle=vehicle, full_tank=True).order_by("-odometer_km")[:2]
    )
    if len(full_tank_logs) < 2:
        return None

    current_full, previous_full = full_tank_logs
    distance = current_full.odometer_km - previous_full.odometer_km
    if distance <= 0:
        return None

    liters_used = (
        FuelLog.objects.filter(
            vehicle=vehicle,
            odometer_km__gt=previous_full.odometer_km,
            odometer_km__lte=current_full.odometer_km,
        ).aggregate(total=Sum("liters"))["total"]
        or Decimal("0")
    )
    if liters_used <= 0:
        return None

    consumption_value = quantize_consumption(distance / liters_used)
    return VehicleConsumption.objects.create(
        vehicle=vehicle,
        source=VehicleConsumption.Source.REAL,
        unit=ConsumptionUnit.KM_PER_LITER.value,
        value=consumption_value,
        is_computed=True,
    )
