from decimal import Decimal

import pytest

from engine.trip import calculate_cost_per_km, calculate_trip_cost
from engine.types import (
    ConsumptionRate,
    ConsumptionUnit,
    TripDistance,
    TripInput,
    VehicleFuelProfile,
)


def make_trip_input(one_way_km, round_trip, occurrences, consumption_value, price):
    return TripInput(
        distance=TripDistance(Decimal(one_way_km), round_trip, occurrences),
        vehicle=VehicleFuelProfile(
            vehicle_id="v1",
            vehicle_name="Test",
            consumption=ConsumptionRate(Decimal(consumption_value), ConsumptionUnit.KM_PER_LITER),
            price_per_unit=Decimal(price),
        ),
    )


def test_basic_trip_cost():
    # sections 16-17: 200km, 10km/L, $2.80/L -> $56, $0.28/km
    trip_input = make_trip_input("200", False, 1, "10", "2.80")
    result = calculate_trip_cost(trip_input)
    assert result.distance_km == Decimal("200")
    assert result.fuel_required == Decimal("20.0000")
    assert result.fuel_cost == Decimal("56.00")
    assert result.cost_per_km == Decimal("0.280")


def test_round_trip_doubles_distance():
    # section 19: round trip must not silently store only the total
    trip_input = make_trip_input("115", True, 1, "10", "1.75")
    result = calculate_trip_cost(trip_input)
    assert result.distance_km == Decimal("230")


def test_round_trip_with_frequency():
    trip_input = make_trip_input("15", True, 22, "14", "2.80")
    result = calculate_trip_cost(trip_input)
    # 15 * 2 * 22 = 660 km/month (section 27)
    assert result.distance_km == Decimal("660")


def test_zero_distance_trip():
    trip_input = make_trip_input("0", False, 1, "10", "2.80")
    result = calculate_trip_cost(trip_input)
    assert result.fuel_required == Decimal("0.0000")
    assert result.fuel_cost == Decimal("0.00")
    assert result.cost_per_km == Decimal("0.000")


def test_negative_one_way_km_raises():
    with pytest.raises(ValueError):
        make_trip_input("-1", False, 1, "10", "2.80").distance.total_km


def test_cost_per_km_zero_distance_returns_zero():
    assert calculate_cost_per_km(Decimal("0"), Decimal("0")) == Decimal("0")


def test_cost_per_km_negative_distance_raises():
    with pytest.raises(ValueError):
        calculate_cost_per_km(Decimal("10"), Decimal("-1"))
