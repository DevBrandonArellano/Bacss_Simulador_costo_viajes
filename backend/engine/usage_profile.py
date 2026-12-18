"""Usage profile (city/highway split) for a trip — Fase 25.

Blends a vehicle's urban and highway consumption readings into one
effective rate, weighted by distance: fuel = city_km / urban_km_per_unit
+ highway_km / highway_km_per_unit. The effective rate is the
distance-weighted harmonic mean of both efficiencies.
"""
from decimal import Decimal

from .conversions import to_km_per_unit
from .precision import quantize_consumption
from .types import ConsumptionRate, ConsumptionUnit

_ELECTRIC_UNITS = {ConsumptionUnit.KM_PER_KWH, ConsumptionUnit.KWH_PER_100KM}


def _is_electric(rate: ConsumptionRate) -> bool:
    return ConsumptionUnit(rate.unit) in _ELECTRIC_UNITS


def blend_consumption(
    city_share_percent: int, urban: ConsumptionRate, highway: ConsumptionRate
) -> ConsumptionRate:
    if not 0 <= city_share_percent <= 100:
        raise ValueError("city_share_percent must be between 0 and 100")
    if _is_electric(urban) != _is_electric(highway):
        raise ValueError("urban and highway readings use incompatible energy units")

    unit = ConsumptionUnit.KM_PER_KWH if _is_electric(urban) else ConsumptionUnit.KM_PER_LITER
    urban_km = to_km_per_unit(urban)
    highway_km = to_km_per_unit(highway)

    if city_share_percent == 100:
        effective = urban_km
    elif city_share_percent == 0:
        effective = highway_km
    else:
        city = Decimal(city_share_percent) / Decimal(100)
        effective = Decimal(1) / (city / urban_km + (Decimal(1) - city) / highway_km)

    return ConsumptionRate(quantize_consumption(effective), unit)
