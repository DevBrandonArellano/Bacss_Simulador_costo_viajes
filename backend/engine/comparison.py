"""Compare the same trip across several vehicles and rank the results
(sections 20-22)."""
from decimal import Decimal

from .trip import calculate_trip_cost
from .types import ComparisonResult, TripCostResult, TripInput


def compare_vehicles(trip_inputs: list[TripInput]) -> ComparisonResult:
    if not trip_inputs:
        raise ValueError("trip_inputs cannot be empty")

    results = [calculate_trip_cost(trip_input) for trip_input in trip_inputs]
    ranked = rank_by_cost(results)

    cheapest = ranked[0]
    most_expensive = ranked[-1]
    savings = most_expensive.fuel_cost - cheapest.fuel_cost

    return ComparisonResult(
        results=ranked,
        cheapest=cheapest,
        most_expensive=most_expensive,
        savings_vs_most_expensive=savings,
    )


def rank_by_cost(results: list[TripCostResult]) -> list[TripCostResult]:
    return sorted(results, key=lambda r: r.fuel_cost)


def rank_by_cost_per_km(results: list[TripCostResult]) -> list[TripCostResult]:
    return sorted(results, key=lambda r: r.cost_per_km)


def rank_by_consumption(results: list[TripCostResult]) -> list[TripCostResult]:
    """Best (most efficient, i.e. highest km per unit) first."""
    return sorted(results, key=lambda r: r.consumption_km_per_unit, reverse=True)


def rank_by_fuel_required(results: list[TripCostResult]) -> list[TripCostResult]:
    return sorted(results, key=lambda r: r.fuel_required)
