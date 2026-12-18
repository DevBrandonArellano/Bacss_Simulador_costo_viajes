"""Orchestration layer for trip creation: resolves consumption/price from
the DB, calls the pure `engine` package to do the actual math, then
persists the frozen results. No calculation happens in this file —
section 100 ("no mezclar cálculo con interfaz")."""
from decimal import Decimal

from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.vehicles.models import Vehicle
from apps.vehicles.services import resolve_fuel_profile
from engine.comparison import compare_vehicles
from engine.precision import quantize_money
from engine.types import TripDistance, TripInput

from .models import Trip, TripVehicleResult


def compute_direct_cost(trip: Trip) -> Decimal:
    """Fuel cost of the selected vehicle plus tolls/parking/other (section 34)
    — the "costo directo del viaje". Shared by `TripSerializer.get_direct_cost`
    and `apps.reports` so the number never drifts between the API and exports
    (section 100: no dupliques lógica)."""
    selected_result = next(
        (r for r in trip.vehicle_results.all() if r.vehicle_id == trip.selected_vehicle_id),
        None,
    )
    fuel_cost = selected_result.fuel_cost if selected_result else Decimal("0")
    extra = sum((c.amount for c in trip.additional_costs.all()), Decimal("0"))
    return quantize_money(fuel_cost + extra)


def create_trip_with_results(owner, trip_data, vehicles_specs) -> Trip:
    vehicle_ids = [spec["vehicle_id"] for spec in vehicles_specs]
    if len(set(vehicle_ids)) != len(vehicle_ids):
        raise ValidationError({"vehicles": "No repitas el mismo vehículo."})

    vehicles_by_id = {
        v.id: v
        for v in Vehicle.objects.filter(owner=owner, id__in=vehicle_ids).select_related(
            "fuel_type"
        )
    }
    missing = set(vehicle_ids) - set(vehicles_by_id)
    if missing:
        raise ValidationError({"vehicles": f"Vehículo(s) no encontrado(s): {sorted(missing)}"})

    trip_distance = TripDistance(
        one_way_km=trip_data["one_way_km"],
        round_trip=trip_data.get("round_trip", False),
        occurrences=trip_data.get("occurrences", 1),
    )

    city_share_percent = trip_data.get("city_share_percent")

    trip_inputs = []
    resolved = []
    for spec in vehicles_specs:
        vehicle = vehicles_by_id[spec["vehicle_id"]]
        profile, fuel_price, source, value, unit, note = resolve_fuel_profile(
            owner, vehicle, spec, city_share_percent
        )

        trip_inputs.append(TripInput(distance=trip_distance, vehicle=profile))
        resolved.append((vehicle, source, value, unit, fuel_price, note))

    comparison = compare_vehicles(trip_inputs)
    results_by_vehicle_id = {int(result.vehicle_id): result for result in comparison.results}

    selected_vehicle_id = trip_data.get("selected_vehicle_id") or int(comparison.cheapest.vehicle_id)
    if selected_vehicle_id not in vehicles_by_id:
        raise ValidationError(
            {"selected_vehicle_id": "Debe ser uno de los vehículos incluidos en la comparación."}
        )

    trip = Trip.objects.create(
        owner=owner,
        name=trip_data.get("name", ""),
        date=trip_data.get("date") or timezone.localdate(),
        origin=trip_data.get("origin", ""),
        destination=trip_data.get("destination", ""),
        one_way_km=trip_data["one_way_km"],
        round_trip=trip_data.get("round_trip", False),
        occurrences=trip_data.get("occurrences", 1),
        total_distance_km=trip_distance.total_km,
        city_share_percent=city_share_percent,
        selected_vehicle_id=selected_vehicle_id,
        notes=trip_data.get("notes", ""),
    )

    TripVehicleResult.objects.bulk_create(
        [
            TripVehicleResult(
                trip=trip,
                vehicle=vehicle,
                consumption_source=source,
                consumption_value=value,
                consumption_unit=unit,
                fuel_price=fuel_price,
                price_per_unit_used=fuel_price.price_per_unit,
                fuel_required=results_by_vehicle_id[vehicle.id].fuel_required,
                fuel_cost=results_by_vehicle_id[vehicle.id].fuel_cost,
                cost_per_km=results_by_vehicle_id[vehicle.id].cost_per_km,
                consumption_note=note,
            )
            for vehicle, source, value, unit, fuel_price, note in resolved
        ]
    )

    return trip
