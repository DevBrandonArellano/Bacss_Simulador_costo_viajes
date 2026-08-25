"""Read-only aggregation queries for the dashboard and charts.

All aggregates are computed over each trip's `selected_vehicle` result
only — the vehicle actually used — never over every vehicle that was
merely compared for cost (section 59-60)."""
from decimal import Decimal

from django.db.models import Count, F, Sum
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from engine.breakeven import calculate_break_even
from engine.precision import quantize_cost_per_km, quantize_fuel, quantize_money
from engine.projection import (
    calculate_annual_projection,
    calculate_monthly_projection,
    calculate_projection_from_frequency,
)
from engine.scenarios import ScenarioVariantResult, calculate_scenario_range
from engine.trip import calculate_trip_cost
from engine.types import TripDistance, TripInput

KM_QUANTIZE = Decimal("0.01")

# Any positive distance works to derive a cost/km, since fuel cost per km
# doesn't depend on the distance chosen — this is just a reference value
# to feed the single-vehicle trip-cost calculator (engine/trip.py).
_REFERENCE_DISTANCE_KM = Decimal("100")


def _selected_results_qs(user):
    from apps.trips.models import TripVehicleResult

    return TripVehicleResult.objects.filter(
        trip__owner=user, vehicle=F("trip__selected_vehicle")
    )


def dashboard_summary(user, year: int, month: int) -> dict:
    from apps.vehicles.models import Vehicle

    aggregates = _selected_results_qs(user).filter(
        trip__date__year=year, trip__date__month=month
    ).aggregate(
        km=Sum("trip__total_distance_km"),
        fuel=Sum("fuel_required"),
        spend=Sum("fuel_cost"),
        trips_count=Count("id"),
    )

    km = (aggregates["km"] or Decimal("0")).quantize(KM_QUANTIZE)
    fuel = quantize_fuel(aggregates["fuel"] or Decimal("0"))
    spend = quantize_money(aggregates["spend"] or Decimal("0"))
    trips_count = aggregates["trips_count"] or 0
    cost_per_km = quantize_cost_per_km(spend / km) if km > 0 else Decimal("0.000")

    return {
        "year": year,
        "month": month,
        "vehicles_count": Vehicle.objects.filter(owner=user).count(),
        "trips_count": trips_count,
        # Rendered as strings, not raw Decimal, so the JSON response never
        # goes through a float — same precision policy as every other
        # money/quantity field in the API (section 76).
        "km": str(km),
        "fuel": str(fuel),
        "spend": str(spend),
        "cost_per_km": str(cost_per_km),
    }


def monthly_history(user, months: int = 6) -> list[dict]:
    today = timezone.localdate()
    year, month = today.year, today.month

    periods = []
    for _ in range(months):
        periods.append((year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    periods.reverse()

    return [
        {
            "month": f"{year:04d}-{month:02d}",
            "km": summary["km"],
            "fuel": summary["fuel"],
            "spend": summary["spend"],
            "trips_count": summary["trips_count"],
        }
        for year, month in periods
        for summary in [dashboard_summary(user, year, month)]
    ]


def cost_by_vehicle(user) -> list[dict]:
    rows = (
        _selected_results_qs(user)
        .values("vehicle_id", "vehicle__name")
        .annotate(
            trips_count=Count("id"),
            km=Sum("trip__total_distance_km"),
            spend=Sum("fuel_cost"),
        )
        .order_by("-spend")
    )
    return [
        {
            "vehicle_id": row["vehicle_id"],
            "vehicle_name": row["vehicle__name"],
            "trips_count": row["trips_count"],
            "km": str((row["km"] or Decimal("0")).quantize(KM_QUANTIZE)),
            "spend": str(quantize_money(row["spend"] or Decimal("0"))),
        }
        for row in rows
    ]


def _get_owned_vehicle(user, vehicle_id: int):
    from apps.vehicles.models import Vehicle

    try:
        return Vehicle.objects.select_related("fuel_type").get(owner=user, id=vehicle_id)
    except Vehicle.DoesNotExist:
        raise ValidationError({"vehicle_id": f"Vehículo {vehicle_id} no encontrado."})


def _cost_per_km_for(user, vehicle_id: int, spec: dict) -> Decimal:
    from apps.vehicles.services import resolve_fuel_profile

    vehicle = _get_owned_vehicle(user, vehicle_id)
    profile, *_ = resolve_fuel_profile(user, vehicle, spec)
    trip_input = TripInput(distance=TripDistance(one_way_km=_REFERENCE_DISTANCE_KM), vehicle=profile)
    return calculate_trip_cost(trip_input).cost_per_km


def vehicle_projection(user, spec: dict) -> dict:
    """Monthly + annual spend projection for one vehicle (sections 25-27)."""
    from apps.vehicles.services import resolve_fuel_profile

    vehicle = _get_owned_vehicle(user, spec["vehicle_id"])
    profile, *_ = resolve_fuel_profile(user, vehicle, spec)

    if spec.get("distance_km_per_month") is not None:
        monthly = calculate_monthly_projection(
            spec["distance_km_per_month"], profile.consumption, profile.price_per_unit
        )
        annual = calculate_annual_projection(
            spec["distance_km_per_month"], profile.consumption, profile.price_per_unit
        )
    else:
        monthly = calculate_projection_from_frequency(
            spec["one_way_km"],
            spec["round_trip"],
            spec["occurrences_per_month"],
            profile.consumption,
            profile.price_per_unit,
        )
        annual = calculate_annual_projection(
            monthly.distance_km, profile.consumption, profile.price_per_unit
        )

    return {
        "vehicle_id": vehicle.id,
        "vehicle_name": vehicle.name,
        "monthly": {
            "distance_km": str(monthly.distance_km),
            "fuel_required": str(monthly.fuel_required),
            "cost": str(monthly.cost),
        },
        "annual": {
            "distance_km": str(annual.distance_km),
            "fuel_required": str(annual.fuel_required),
            "cost": str(annual.cost),
        },
    }


def vehicle_break_even(user, vehicle_a_spec: dict, vehicle_b_spec: dict, price_difference: Decimal | None) -> dict:
    """Kilometers needed to recover vehicle B's extra purchase price over
    vehicle A through fuel savings (section 55)."""
    vehicle_a = _get_owned_vehicle(user, vehicle_a_spec["vehicle_id"])
    vehicle_b = _get_owned_vehicle(user, vehicle_b_spec["vehicle_id"])

    if price_difference is None:
        if vehicle_a.purchase_price is None or vehicle_b.purchase_price is None:
            raise ValidationError(
                {
                    "price_difference": (
                        "Ninguno de los vehículos tiene purchase_price registrado; "
                        "envía price_difference explícitamente."
                    )
                }
            )
        price_difference = vehicle_b.purchase_price - vehicle_a.purchase_price

    if price_difference < 0:
        raise ValidationError(
            {
                "price_difference": (
                    "vehicle_b debe ser el vehículo más caro de comprar. Invierte "
                    "vehicle_a/vehicle_b, o envía price_difference explícitamente "
                    "(no negativo)."
                )
            }
        )

    cost_per_km_a = _cost_per_km_for(user, vehicle_a.id, vehicle_a_spec)
    cost_per_km_b = _cost_per_km_for(user, vehicle_b.id, vehicle_b_spec)

    result = calculate_break_even(price_difference, cost_per_km_a, cost_per_km_b)

    return {
        "vehicle_a": {"id": vehicle_a.id, "name": vehicle_a.name, "cost_per_km": str(result.cost_per_km_a)},
        "vehicle_b": {"id": vehicle_b.id, "name": vehicle_b.name, "cost_per_km": str(result.cost_per_km_b)},
        "price_difference": str(price_difference),
        "savings_per_km": str(result.savings_per_km),
        "breakeven_km": str(result.breakeven_km) if result.breakeven_km is not None else None,
    }


def _resolve_monthly_distance(spec: dict) -> Decimal:
    """Same flat-vs-frequency choice as `vehicle_projection` above, kept
    separate to avoid touching that function's already-tested behavior;
    mirrors the round-trip multiplier in `engine.types.TripDistance.total_km`
    / `engine.projection.calculate_projection_from_frequency`."""
    if spec.get("distance_km_per_month") is not None:
        return spec["distance_km_per_month"]
    multiplier = Decimal(2) if spec["round_trip"] else Decimal(1)
    return spec["one_way_km"] * multiplier * Decimal(spec["occurrences_per_month"])


def _serialize_scenario_variant(variant: ScenarioVariantResult) -> dict:
    return {
        "distance_km": str(variant.distance_km),
        "fuel_required": str(variant.fuel_required),
        "fuel_cost": str(variant.fuel_cost),
        "maintenance_cost": str(variant.maintenance_cost),
        "total_cost": str(variant.total_cost),
    }


def vehicle_scenario_range(user, spec: dict) -> dict:
    """Optimistic / normal / pessimistic monthly spend range for one vehicle
    (section 57-58), reusing the same distance and fuel-profile resolution
    as `vehicle_projection`."""
    from apps.maintenance.services import maintenance_cost_per_km as _computed_maintenance_cost_per_km
    from apps.vehicles.services import resolve_fuel_profile

    vehicle = _get_owned_vehicle(user, spec["vehicle_id"])
    profile, *_ = resolve_fuel_profile(user, vehicle, spec)
    distance_km_per_month = _resolve_monthly_distance(spec)

    maintenance_override = spec.get("maintenance_cost_per_km")
    if maintenance_override is not None:
        maintenance_cost_per_km = maintenance_override
    else:
        computed = _computed_maintenance_cost_per_km(vehicle)["cost_per_km"]
        maintenance_cost_per_km = Decimal(computed) if computed is not None else Decimal("0")

    result = calculate_scenario_range(
        distance_km_per_month=distance_km_per_month,
        consumption=profile.consumption,
        price_per_unit=profile.price_per_unit,
        maintenance_cost_per_km=maintenance_cost_per_km,
    )

    return {
        "vehicle_id": vehicle.id,
        "vehicle_name": vehicle.name,
        "distance_km_per_month": str(distance_km_per_month),
        "maintenance_cost_per_km": str(maintenance_cost_per_km),
        "optimistic": _serialize_scenario_variant(result.optimistic),
        "normal": _serialize_scenario_variant(result.normal),
        "pessimistic": _serialize_scenario_variant(result.pessimistic),
    }
