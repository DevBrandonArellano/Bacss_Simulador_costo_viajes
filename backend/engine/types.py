"""Input/output data structures for the calculation engine.

Every function in this package receives and returns these dataclasses only —
never a Django model or a QuerySet. This keeps the engine testable with plain
pytest and free of any HTTP/DB/Django dependency (section 75 of the spec).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum


class ConsumptionUnit(str, Enum):
    KM_PER_LITER = "km_per_liter"
    LITERS_PER_100KM = "liters_per_100km"
    MPG = "mpg"
    KM_PER_KWH = "km_per_kwh"
    KWH_PER_100KM = "kwh_per_100km"


@dataclass(frozen=True)
class ConsumptionRate:
    value: Decimal
    unit: ConsumptionUnit


@dataclass(frozen=True)
class TripDistance:
    """Distance of a trip, keeping the inputs that produced the total
    (section 19: never store only the total without knowing where it came
    from)."""

    one_way_km: Decimal
    round_trip: bool = False
    occurrences: int = 1

    @property
    def total_km(self) -> Decimal:
        if self.one_way_km < 0:
            raise ValueError("one_way_km cannot be negative")
        if self.occurrences < 1:
            raise ValueError("occurrences must be at least 1")
        multiplier = Decimal(2) if self.round_trip else Decimal(1)
        return self.one_way_km * multiplier * Decimal(self.occurrences)


@dataclass(frozen=True)
class VehicleFuelProfile:
    vehicle_id: str
    vehicle_name: str
    consumption: ConsumptionRate
    price_per_unit: Decimal
    fuel_label: str = ""


@dataclass(frozen=True)
class TripInput:
    distance: TripDistance
    vehicle: VehicleFuelProfile


@dataclass(frozen=True)
class TripCostResult:
    vehicle_id: str
    vehicle_name: str
    distance_km: Decimal
    consumption_km_per_unit: Decimal
    fuel_required: Decimal
    price_per_unit: Decimal
    fuel_cost: Decimal
    cost_per_km: Decimal


@dataclass(frozen=True)
class ComparisonResult:
    results: list[TripCostResult] = field(default_factory=list)
    cheapest: TripCostResult | None = None
    most_expensive: TripCostResult | None = None
    savings_vs_most_expensive: Decimal = Decimal("0")


@dataclass(frozen=True)
class ProjectionResult:
    distance_km: Decimal
    fuel_required: Decimal
    cost: Decimal


@dataclass(frozen=True)
class BreakEvenResult:
    price_difference: Decimal
    cost_per_km_a: Decimal
    cost_per_km_b: Decimal
    savings_per_km: Decimal
    breakeven_km: Decimal | None


@dataclass(frozen=True)
class ScenarioVariantResult:
    """One tier (optimistic/normal/pessimistic) of a spend scenario
    (section 57-58)."""

    distance_km: Decimal
    fuel_required: Decimal
    fuel_cost: Decimal
    maintenance_cost: Decimal
    total_cost: Decimal


@dataclass(frozen=True)
class ScenarioRangeResult:
    optimistic: ScenarioVariantResult
    normal: ScenarioVariantResult
    pessimistic: ScenarioVariantResult
