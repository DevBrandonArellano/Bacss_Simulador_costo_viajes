"""Monthly / annual spend projections (sections 25-27)."""
from decimal import Decimal

from .fuel import calculate_fuel_cost, calculate_fuel_required
from .precision import quantize_fuel, quantize_money
from .types import ConsumptionRate, ProjectionResult


def calculate_monthly_projection(
    distance_km_per_month: Decimal,
    consumption: ConsumptionRate,
    price_per_unit: Decimal,
) -> ProjectionResult:
    fuel_required = calculate_fuel_required(distance_km_per_month, consumption)
    cost = calculate_fuel_cost(fuel_required, price_per_unit)
    return ProjectionResult(
        distance_km=distance_km_per_month,
        fuel_required=quantize_fuel(fuel_required),
        cost=quantize_money(cost),
    )


def calculate_annual_projection(
    distance_km_per_month: Decimal,
    consumption: ConsumptionRate,
    price_per_unit: Decimal,
) -> ProjectionResult:
    annual_distance = distance_km_per_month * Decimal(12)
    fuel_required = calculate_fuel_required(annual_distance, consumption)
    cost = calculate_fuel_cost(fuel_required, price_per_unit)
    return ProjectionResult(
        distance_km=annual_distance,
        fuel_required=quantize_fuel(fuel_required),
        cost=quantize_money(cost),
    )


def calculate_projection_from_frequency(
    one_way_km: Decimal,
    round_trip: bool,
    occurrences_per_month: int,
    consumption: ConsumptionRate,
    price_per_unit: Decimal,
) -> ProjectionResult:
    """Build a monthly projection from a recurring route + frequency
    (section 27) instead of requiring the user to know their monthly km."""
    if one_way_km < 0:
        raise ValueError("one_way_km cannot be negative")
    if occurrences_per_month < 0:
        raise ValueError("occurrences_per_month cannot be negative")

    multiplier = Decimal(2) if round_trip else Decimal(1)
    monthly_distance = one_way_km * multiplier * Decimal(occurrences_per_month)
    return calculate_monthly_projection(monthly_distance, consumption, price_per_unit)
