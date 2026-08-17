"""Consumption unit conversions (section 12 of the spec).

The internal standard unit is "distance covered per energy unit"
(km per liter for liquid fuel, km per kWh for electricity). All other
representations (L/100km, mpg, kWh/100km) are converted to/from it here.
"""
from decimal import Decimal

from .types import ConsumptionRate, ConsumptionUnit

# 1 US mpg = 1.609344 km / 3.785411784 L
MPG_TO_KM_PER_LITER = Decimal("1.609344") / Decimal("3.785411784")


def to_km_per_unit(rate: ConsumptionRate) -> Decimal:
    """Normalize any ConsumptionRate to km covered per energy unit."""
    value = rate.value
    if value <= 0:
        raise ValueError("Consumption value must be positive")

    if rate.unit in (ConsumptionUnit.KM_PER_LITER, ConsumptionUnit.KM_PER_KWH):
        return value
    if rate.unit in (ConsumptionUnit.LITERS_PER_100KM, ConsumptionUnit.KWH_PER_100KM):
        return Decimal(100) / value
    if rate.unit == ConsumptionUnit.MPG:
        return value * MPG_TO_KM_PER_LITER

    raise ValueError(f"Unsupported consumption unit: {rate.unit}")


def km_per_liter_to_liters_per_100km(km_per_liter: Decimal) -> Decimal:
    if km_per_liter <= 0:
        raise ValueError("km_per_liter must be positive")
    return Decimal(100) / km_per_liter


def liters_per_100km_to_km_per_liter(liters_per_100km: Decimal) -> Decimal:
    if liters_per_100km <= 0:
        raise ValueError("liters_per_100km must be positive")
    return Decimal(100) / liters_per_100km


def km_per_liter_to_mpg(km_per_liter: Decimal) -> Decimal:
    if km_per_liter <= 0:
        raise ValueError("km_per_liter must be positive")
    return km_per_liter / MPG_TO_KM_PER_LITER


def mpg_to_km_per_liter(mpg: Decimal) -> Decimal:
    if mpg <= 0:
        raise ValueError("mpg must be positive")
    return mpg * MPG_TO_KM_PER_LITER
