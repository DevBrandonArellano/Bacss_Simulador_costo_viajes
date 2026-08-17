"""Basic fuel-required / fuel-cost calculations (sections 16-17)."""
from decimal import Decimal

from .conversions import to_km_per_unit
from .types import ConsumptionRate


def calculate_fuel_required(distance_km: Decimal, consumption: ConsumptionRate) -> Decimal:
    if distance_km < 0:
        raise ValueError("distance_km cannot be negative")
    if distance_km == 0:
        return Decimal("0")
    km_per_unit = to_km_per_unit(consumption)
    return distance_km / km_per_unit


def calculate_fuel_cost(fuel_required: Decimal, price_per_unit: Decimal) -> Decimal:
    if fuel_required < 0:
        raise ValueError("fuel_required cannot be negative")
    if price_per_unit < 0:
        raise ValueError("price_per_unit cannot be negative")
    return fuel_required * price_per_unit
