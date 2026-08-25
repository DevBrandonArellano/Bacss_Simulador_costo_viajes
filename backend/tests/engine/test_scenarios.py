from decimal import Decimal

import pytest

from engine.scenarios import (
    NORMAL_FACTORS,
    OPTIMISTIC_FACTORS,
    PESSIMISTIC_FACTORS,
    ScenarioFactors,
    calculate_scenario_range,
    calculate_scenario_variant,
)
from engine.types import ConsumptionRate, ConsumptionUnit

RATE_14_KM_L = ConsumptionRate(Decimal("14"), ConsumptionUnit.KM_PER_LITER)


def test_scenarios_section_57_normal_matches_plain_projection():
    # Normal factors (all 1) must reproduce the same fuel numbers as the
    # existing projection math (2000 km/month, 14 km/L, $2.80/L -> 142.86 L,
    # same worked example as test_monthly_projection_section_25) plus zero
    # maintenance since no cost/km was supplied.
    variant = calculate_scenario_variant(
        distance_km_per_month=Decimal("2000"),
        consumption=RATE_14_KM_L,
        price_per_unit=Decimal("2.80"),
        maintenance_cost_per_km=Decimal("0"),
        factors=NORMAL_FACTORS,
    )
    assert variant.fuel_required.quantize(Decimal("0.01")) == Decimal("142.86")
    assert variant.maintenance_cost == Decimal("0.00")
    assert variant.total_cost == variant.fuel_cost


def test_scenarios_section_57_pessimistic_uses_more_fuel_at_higher_price():
    factors = ScenarioFactors(
        fuel_consumption_multiplier=Decimal("1.10"),
        fuel_price_multiplier=Decimal("1.10"),
        maintenance_multiplier=Decimal("1.10"),
    )
    normal = calculate_scenario_variant(
        Decimal("1000"), RATE_14_KM_L, Decimal("2.00"), Decimal("0.05"), NORMAL_FACTORS
    )
    pessimistic = calculate_scenario_variant(
        Decimal("1000"), RATE_14_KM_L, Decimal("2.00"), Decimal("0.05"), factors
    )
    # Multiplier is applied to the unrounded baseline fuel (1000/14 L),
    # matching calculate_scenario_variant's own order of operations, so this
    # doesn't compound rounding from the already-quantized `normal` result.
    from engine.fuel import calculate_fuel_required
    from engine.precision import quantize_fuel

    unrounded_baseline = calculate_fuel_required(Decimal("1000"), RATE_14_KM_L)
    expected_fuel = quantize_fuel(unrounded_baseline * Decimal("1.10"))
    assert pessimistic.fuel_required == expected_fuel
    assert pessimistic.total_cost > normal.total_cost


def test_scenarios_section_58_optimistic_is_cheaper_than_pessimistic():
    optimistic = calculate_scenario_variant(
        Decimal("1000"), RATE_14_KM_L, Decimal("2.00"), Decimal("0.05"), OPTIMISTIC_FACTORS
    )
    normal = calculate_scenario_variant(
        Decimal("1000"), RATE_14_KM_L, Decimal("2.00"), Decimal("0.05"), NORMAL_FACTORS
    )
    pessimistic = calculate_scenario_variant(
        Decimal("1000"), RATE_14_KM_L, Decimal("2.00"), Decimal("0.05"), PESSIMISTIC_FACTORS
    )
    assert optimistic.total_cost < normal.total_cost < pessimistic.total_cost


def test_scenarios_section_58_range_returns_all_three_tiers_in_order():
    result = calculate_scenario_range(
        distance_km_per_month=Decimal("1000"),
        consumption=RATE_14_KM_L,
        price_per_unit=Decimal("2.00"),
        maintenance_cost_per_km=Decimal("0.05"),
    )
    assert result.optimistic.total_cost < result.normal.total_cost < result.pessimistic.total_cost


def test_scenarios_section_58_range_defaults_maintenance_to_zero():
    result = calculate_scenario_range(
        distance_km_per_month=Decimal("1000"),
        consumption=RATE_14_KM_L,
        price_per_unit=Decimal("2.00"),
    )
    assert result.normal.maintenance_cost == Decimal("0.00")


def test_scenario_variant_rejects_negative_distance():
    with pytest.raises(ValueError):
        calculate_scenario_variant(
            Decimal("-1"), RATE_14_KM_L, Decimal("2.00"), Decimal("0.05"), NORMAL_FACTORS
        )


def test_scenario_variant_rejects_negative_maintenance_cost():
    with pytest.raises(ValueError):
        calculate_scenario_variant(
            Decimal("1000"), RATE_14_KM_L, Decimal("2.00"), Decimal("-0.01"), NORMAL_FACTORS
        )


def test_scenario_factors_reject_non_positive_multiplier():
    with pytest.raises(ValueError):
        ScenarioFactors(
            fuel_consumption_multiplier=Decimal("0"),
            fuel_price_multiplier=Decimal("1"),
            maintenance_multiplier=Decimal("1"),
        )
    with pytest.raises(ValueError):
        ScenarioFactors(
            fuel_consumption_multiplier=Decimal("1"),
            fuel_price_multiplier=Decimal("-0.5"),
            maintenance_multiplier=Decimal("1"),
        )
