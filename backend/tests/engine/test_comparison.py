from decimal import Decimal

import pytest

from engine.comparison import compare_vehicles, rank_by_cost_per_km
from engine.types import (
    ConsumptionRate,
    ConsumptionUnit,
    TripDistance,
    TripInput,
    VehicleFuelProfile,
)


def _vehicle_trip(vehicle_id, name, consumption, price, distance_km="115"):
    return TripInput(
        distance=TripDistance(Decimal(distance_km), round_trip=False),
        vehicle=VehicleFuelProfile(
            vehicle_id=vehicle_id,
            vehicle_name=name,
            consumption=ConsumptionRate(Decimal(consumption), ConsumptionUnit.KM_PER_LITER),
            price_per_unit=Decimal(price),
        ),
    )


def test_quito_ibarra_comparison_matches_spec_table():
    # section 21: Quito -> Ibarra, 115 km
    corolla = _vehicle_trip("corolla", "Corolla", "14", "2.80")
    tucson = _vehicle_trip("tucson", "Tucson", "11", "2.80")
    dmax = _vehicle_trip("dmax", "D-Max", "10", "1.75")

    comparison = compare_vehicles([corolla, tucson, dmax])

    # Note: the spec's illustrative table (section 21) rounds liters to 2
    # decimals *before* multiplying by price (8.21 L x $2.80 = $22.99 for
    # the Corolla). Per section 76 ("internamente conservar precisión"),
    # this engine keeps full precision until the final cost is quantized,
    # so 115km / 14km/L x $2.80 = 322/14 = $23.00 exactly for the Corolla.
    # The cheapest/most-expensive/savings figures are unaffected and match
    # the spec exactly.
    by_id = {r.vehicle_id: r for r in comparison.results}
    assert by_id["corolla"].fuel_cost == Decimal("23.00")
    assert by_id["tucson"].fuel_cost == Decimal("29.27")
    assert by_id["dmax"].fuel_cost == Decimal("20.13")

    # section 21: "más económico: D-Max", diferencia con más caro: $9.14
    assert comparison.cheapest.vehicle_id == "dmax"
    assert comparison.most_expensive.vehicle_id == "tucson"
    assert comparison.savings_vs_most_expensive == Decimal("9.14")

    # ranking must be ascending by cost
    assert [r.vehicle_id for r in comparison.results] == ["dmax", "corolla", "tucson"]


def test_compare_vehicles_empty_raises():
    with pytest.raises(ValueError):
        compare_vehicles([])


def test_rank_by_cost_per_km():
    corolla = _vehicle_trip("corolla", "Corolla", "14", "2.80")
    tucson = _vehicle_trip("tucson", "Tucson", "11", "2.80")
    dmax = _vehicle_trip("dmax", "D-Max", "10", "1.75")

    comparison = compare_vehicles([corolla, tucson, dmax])
    ranked = rank_by_cost_per_km(comparison.results)
    assert [r.vehicle_id for r in ranked] == ["dmax", "corolla", "tucson"]
