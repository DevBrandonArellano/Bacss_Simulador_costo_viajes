"""Total Cost of Ownership per km (sections 43-44): combines fuel,
maintenance, insurance, tax and depreciation into a single cost/km,
broken down by category so the UI can show where the money goes."""
from decimal import Decimal

from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.maintenance.services import maintenance_cost_per_km
from engine.precision import quantize_cost_per_km, quantize_money
from engine.trip import calculate_cost_per_km, calculate_trip_cost
from engine.types import TripDistance, TripInput

from .models import DepreciationRecord, Insurance, Periodicity, Tax

_REFERENCE_DISTANCE_KM = Decimal("100")


def _annualized(amount: Decimal, periodicity: str) -> Decimal:
    if periodicity == Periodicity.MONTHLY:
        return amount * Decimal(12)
    if periodicity == Periodicity.ANNUAL:
        return amount
    return Decimal("0")  # one_time costs aren't part of a recurring annual estimate


def annual_insurance_cost(vehicle, at_date=None) -> Decimal:
    at_date = at_date or timezone.localdate()
    active = Insurance.objects.filter(vehicle=vehicle, start_date__lte=at_date).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=at_date)
    )
    return sum((_annualized(i.premium, i.periodicity) for i in active), Decimal("0"))


def annual_tax_cost(vehicle) -> Decimal:
    """Sums the *latest* record per distinct tax name (section 40) —
    "Matrícula" paid every January is one recurring cost, not one more
    line added to the total every year it's logged (same idea as
    FuelPrice.current_for: the newest entry replaces, not accumulates)."""
    latest_by_name = {}
    for tax in Tax.objects.filter(vehicle=vehicle).order_by("paid_date"):
        latest_by_name[tax.name] = tax
    return sum(
        (_annualized(t.amount, t.periodicity) for t in latest_by_name.values()), Decimal("0")
    )


def depreciation_cost_per_km(vehicle) -> Decimal | None:
    latest = DepreciationRecord.objects.filter(vehicle=vehicle).order_by("-date").first()
    current_value = latest.estimated_value if latest else vehicle.estimated_current_value
    if vehicle.purchase_price is None or current_value is None:
        return None
    if vehicle.current_odometer_km <= 0:
        return None
    lost_value = vehicle.purchase_price - current_value
    if lost_value <= 0:
        return Decimal("0")
    return quantize_cost_per_km(calculate_cost_per_km(lost_value, vehicle.current_odometer_km))


def fuel_cost_per_km(owner, vehicle) -> Decimal | None:
    from apps.vehicles.services import resolve_fuel_profile

    try:
        profile, *_ = resolve_fuel_profile(owner, vehicle, {})
    except ValidationError:
        return None
    trip_input = TripInput(distance=TripDistance(one_way_km=_REFERENCE_DISTANCE_KM), vehicle=profile)
    return calculate_trip_cost(trip_input).cost_per_km


def total_cost_of_ownership(owner, vehicle, annual_km: Decimal) -> dict:
    if annual_km <= 0:
        raise ValidationError({"annual_km": "Debe ser mayor a 0."})

    fuel = fuel_cost_per_km(owner, vehicle)
    maintenance = maintenance_cost_per_km(vehicle)
    maintenance_per_km = (
        Decimal(maintenance["cost_per_km"]) if maintenance["cost_per_km"] is not None else None
    )
    insurance_per_km = quantize_cost_per_km(annual_insurance_cost(vehicle) / annual_km)
    tax_per_km = quantize_cost_per_km(annual_tax_cost(vehicle) / annual_km)
    depreciation_per_km = depreciation_cost_per_km(vehicle)

    breakdown = {
        "fuel": fuel,
        "maintenance": maintenance_per_km,
        "insurance": insurance_per_km,
        "tax": tax_per_km,
        "depreciation": depreciation_per_km,
    }
    total = sum((v for v in breakdown.values() if v is not None), Decimal("0"))

    return {
        "vehicle_id": vehicle.id,
        "vehicle_name": vehicle.name,
        "annual_km": str(annual_km),
        "breakdown": {k: (str(v) if v is not None else None) for k, v in breakdown.items()},
        "total_cost_per_km": str(quantize_cost_per_km(total)),
        "estimated_annual_cost": str(quantize_money(total * annual_km)),
    }
