"""Full trip cost calculation for a single vehicle (sections 16-18)."""
from decimal import Decimal

from .conversions import to_km_per_unit
from .fuel import calculate_fuel_cost, calculate_fuel_required
from .precision import quantize_cost_per_km, quantize_fuel, quantize_money
from .types import TripCostResult, TripInput


def calculate_cost_per_km(cost: Decimal, distance_km: Decimal) -> Decimal:
    if distance_km < 0:
        raise ValueError("distance_km cannot be negative")
    if distance_km == 0:
        return Decimal("0")
    return cost / distance_km


def calculate_trip_cost(trip_input: TripInput) -> TripCostResult:
    distance_km = trip_input.distance.total_km
    vehicle = trip_input.vehicle

    fuel_required = calculate_fuel_required(distance_km, vehicle.consumption)
    fuel_cost = calculate_fuel_cost(fuel_required, vehicle.price_per_unit)
    cost_per_km = calculate_cost_per_km(fuel_cost, distance_km)

    return TripCostResult(
        vehicle_id=vehicle.vehicle_id,
        vehicle_name=vehicle.vehicle_name,
        distance_km=distance_km,
        consumption_km_per_unit=to_km_per_unit(vehicle.consumption),
        fuel_required=quantize_fuel(fuel_required),
        price_per_unit=vehicle.price_per_unit,
        fuel_cost=quantize_money(fuel_cost),
        cost_per_km=quantize_cost_per_km(cost_per_km),
    )
