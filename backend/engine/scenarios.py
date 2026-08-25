"""Optimistic / normal / pessimistic monthly-spend scenarios (section 57-58).

Reuses the existing fuel-required/fuel-cost math (engine/fuel.py) instead of
duplicating it. Each tier is a multiplier applied to the *amount of fuel
consumed* — not to the raw consumption value, whose direction of "better"
depends on the unit (km/L vs L/100km go opposite ways) — plus multipliers on
fuel price and maintenance cost/km. A multiplier of 1 (NORMAL_FACTORS)
reproduces the plain projection exactly.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .fuel import calculate_fuel_cost, calculate_fuel_required
from .precision import quantize_fuel, quantize_money
from .types import ConsumptionRate, ScenarioRangeResult, ScenarioVariantResult


@dataclass(frozen=True)
class ScenarioFactors:
    """Multipliers applied on top of the normal-scenario baseline.

    ``fuel_consumption_multiplier`` > 1 means the vehicle burns MORE fuel
    than the baseline (worse efficiency); ``fuel_price_multiplier`` and
    ``maintenance_multiplier`` > 1 mean higher unit costs. All three must be
    strictly positive — a multiplier of 0 or less has no real-world meaning
    here.
    """

    fuel_consumption_multiplier: Decimal
    fuel_price_multiplier: Decimal
    maintenance_multiplier: Decimal

    def __post_init__(self) -> None:
        for name in (
            "fuel_consumption_multiplier",
            "fuel_price_multiplier",
            "maintenance_multiplier",
        ):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")


OPTIMISTIC_FACTORS = ScenarioFactors(
    fuel_consumption_multiplier=Decimal("0.90"),
    fuel_price_multiplier=Decimal("0.90"),
    maintenance_multiplier=Decimal("0.90"),
)
NORMAL_FACTORS = ScenarioFactors(
    fuel_consumption_multiplier=Decimal("1"),
    fuel_price_multiplier=Decimal("1"),
    maintenance_multiplier=Decimal("1"),
)
PESSIMISTIC_FACTORS = ScenarioFactors(
    fuel_consumption_multiplier=Decimal("1.10"),
    fuel_price_multiplier=Decimal("1.10"),
    maintenance_multiplier=Decimal("1.10"),
)


def calculate_scenario_variant(
    distance_km_per_month: Decimal,
    consumption: ConsumptionRate,
    price_per_unit: Decimal,
    maintenance_cost_per_km: Decimal,
    factors: ScenarioFactors,
) -> ScenarioVariantResult:
    if distance_km_per_month < 0:
        raise ValueError("distance_km_per_month cannot be negative")
    if maintenance_cost_per_km < 0:
        raise ValueError("maintenance_cost_per_km cannot be negative")

    baseline_fuel = calculate_fuel_required(distance_km_per_month, consumption)
    fuel_required = baseline_fuel * factors.fuel_consumption_multiplier
    adjusted_price = price_per_unit * factors.fuel_price_multiplier
    fuel_cost = calculate_fuel_cost(fuel_required, adjusted_price)
    maintenance_cost = (
        maintenance_cost_per_km * factors.maintenance_multiplier * distance_km_per_month
    )

    return ScenarioVariantResult(
        distance_km=distance_km_per_month,
        fuel_required=quantize_fuel(fuel_required),
        fuel_cost=quantize_money(fuel_cost),
        maintenance_cost=quantize_money(maintenance_cost),
        total_cost=quantize_money(fuel_cost + maintenance_cost),
    )


def calculate_scenario_range(
    distance_km_per_month: Decimal,
    consumption: ConsumptionRate,
    price_per_unit: Decimal,
    maintenance_cost_per_km: Decimal = Decimal("0"),
    optimistic_factors: ScenarioFactors = OPTIMISTIC_FACTORS,
    normal_factors: ScenarioFactors = NORMAL_FACTORS,
    pessimistic_factors: ScenarioFactors = PESSIMISTIC_FACTORS,
) -> ScenarioRangeResult:
    return ScenarioRangeResult(
        optimistic=calculate_scenario_variant(
            distance_km_per_month, consumption, price_per_unit, maintenance_cost_per_km, optimistic_factors
        ),
        normal=calculate_scenario_variant(
            distance_km_per_month, consumption, price_per_unit, maintenance_cost_per_km, normal_factors
        ),
        pessimistic=calculate_scenario_variant(
            distance_km_per_month, consumption, price_per_unit, maintenance_cost_per_km, pessimistic_factors
        ),
    )
