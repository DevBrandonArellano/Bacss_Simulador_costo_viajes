"""Shared resolution of "which consumption reading and which fuel price
should this calculation use for this vehicle" (sections 13, 15, 11).

Used by trip creation, projections and break-even — every place that turns
a vehicle + a consumption spec into an `engine.types.VehicleFuelProfile`
goes through here so the official/real/custom resolution rules only live
in one place (section 100: no duplicar lógica)."""
from decimal import Decimal

from rest_framework.exceptions import ValidationError

from apps.fuel.models import FuelPrice
from engine.types import ConsumptionRate, ConsumptionUnit, VehicleFuelProfile
from engine.usage_profile import blend_consumption

from .models import Vehicle, VehicleConsumption


_SCENARIO_LABELS = {
    VehicleConsumption.Scenario.URBAN: "urbano",
    VehicleConsumption.Scenario.HIGHWAY: "carretera",
}
_FALLBACK_LABELS = {
    VehicleConsumption.Scenario.MIXED: "mixto",
    "": "general",
    VehicleConsumption.Scenario.URBAN: "urbano",
    VehicleConsumption.Scenario.HIGHWAY: "de carretera",
}
_OTHER_SCENARIO = {
    VehicleConsumption.Scenario.URBAN: VehicleConsumption.Scenario.HIGHWAY,
    VehicleConsumption.Scenario.HIGHWAY: VehicleConsumption.Scenario.URBAN,
}


def _latest_reading(vehicle: Vehicle, source: str, scenario: str | None = None):
    readings = VehicleConsumption.objects.filter(vehicle=vehicle, source=source)
    if scenario is not None:
        readings = readings.filter(scenario=scenario)
    return readings.order_by("-created_at", "-id").first()


def _first_reading(vehicle: Vehicle, source: str, scenarios: list[str]):
    """Returns (reading, scenario_found) for the first scenario in
    `scenarios` that has a reading of `source`, or (None, None)."""
    for scenario in scenarios:
        reading = _latest_reading(vehicle, source, scenario)
        if reading is not None:
            return reading, scenario
    return None, None


def _missing_consumption_error(vehicle: Vehicle, source: str) -> ValidationError:
    return ValidationError(
        {
            "vehicles": (
                f"El vehículo '{vehicle.name}' no tiene un consumo registrado "
                f"con fuente '{source}'."
            )
        }
    )


def _resolve_with_profile(vehicle: Vehicle, source: str, city_share_percent: int):
    needed = []
    if city_share_percent > 0:
        needed.append(VehicleConsumption.Scenario.URBAN)
    if city_share_percent < 100:
        needed.append(VehicleConsumption.Scenario.HIGHWAY)

    readings = {}
    notes = []
    for scenario in needed:
        # Último recurso: el otro escenario. Solo se falla si la fuente no
        # tiene ningún consumo (spec Fase 25: no romper la comparación).
        reading, found = _first_reading(
            vehicle,
            source,
            [scenario, VehicleConsumption.Scenario.MIXED, "", _OTHER_SCENARIO[scenario]],
        )
        if reading is None:
            raise _missing_consumption_error(vehicle, source)
        if found != scenario:
            notes.append(
                f"Usó consumo {_FALLBACK_LABELS[found]} en lugar de {_SCENARIO_LABELS[scenario]}"
            )
        readings[scenario] = reading

    note = "; ".join(notes)
    if len(readings) == 1:
        (reading,) = readings.values()
        return source, reading.value, reading.unit, note

    urban = readings[VehicleConsumption.Scenario.URBAN]
    highway = readings[VehicleConsumption.Scenario.HIGHWAY]
    try:
        blended = blend_consumption(
            city_share_percent,
            ConsumptionRate(urban.value, ConsumptionUnit(urban.unit)),
            ConsumptionRate(highway.value, ConsumptionUnit(highway.unit)),
        )
    except ValueError:
        raise ValidationError(
            {
                "vehicles": (
                    f"El vehículo '{vehicle.name}' tiene consumos urbano y de carretera "
                    f"con unidades de energía incompatibles."
                )
            }
        )
    return source, blended.value, blended.unit.value, note


def resolve_consumption(vehicle: Vehicle, spec: dict, city_share_percent: int | None = None):
    """Returns (source, value, unit, note) for a vehicle given a consumption
    spec dict with either `custom_consumption_value`/`custom_consumption_unit`
    or a `consumption_source` (default: official).

    Without a usage profile (`city_share_percent is None`) the reading is
    chosen mixed -> unlabeled -> most recent of any scenario. With a profile
    (Fase 25) the urban/highway readings are blended by distance, each one
    falling back to mixed -> unlabeled; `note` explains any fallback. A
    custom consumption is explicit and is never weighted."""
    custom_value = spec.get("custom_consumption_value")
    custom_unit = spec.get("custom_consumption_unit")
    if custom_value is not None or custom_unit is not None:
        if custom_value is None or custom_unit is None:
            raise ValidationError(
                {
                    "vehicles": (
                        "custom_consumption_value y custom_consumption_unit deben "
                        "enviarse juntos."
                    )
                }
            )
        return VehicleConsumption.Source.CUSTOM, custom_value, custom_unit, ""

    source = spec.get("consumption_source") or VehicleConsumption.Source.OFFICIAL

    if city_share_percent is not None:
        return _resolve_with_profile(vehicle, source, city_share_percent)

    consumption, _ = _first_reading(vehicle, source, [VehicleConsumption.Scenario.MIXED, ""])
    if consumption is None:
        consumption = _latest_reading(vehicle, source)
    if consumption is None:
        raise _missing_consumption_error(vehicle, source)
    return source, consumption.value, consumption.unit, ""


def resolve_fuel_profile(
    owner, vehicle: Vehicle, spec: dict, city_share_percent: int | None = None
) -> tuple[VehicleFuelProfile, FuelPrice, str, Decimal, str, str]:
    """Resolves a vehicle + consumption spec into an engine-ready
    `VehicleFuelProfile`, plus the raw (source, value, unit, fuel_price)
    pieces callers need to persist or report back, plus the fallback note."""
    source, value, unit, note = resolve_consumption(vehicle, spec, city_share_percent)

    fuel_price = FuelPrice.objects.current_for(owner=owner, fuel_type=vehicle.fuel_type)
    if fuel_price is None:
        raise ValidationError(
            {
                "vehicles": (
                    f"No hay un precio configurado para el combustible de "
                    f"'{vehicle.name}'."
                )
            }
        )

    profile = VehicleFuelProfile(
        vehicle_id=str(vehicle.id),
        vehicle_name=vehicle.name,
        consumption=ConsumptionRate(Decimal(value), ConsumptionUnit(unit)),
        price_per_unit=fuel_price.price_per_unit,
        fuel_label=vehicle.fuel_type.name,
    )
    return profile, fuel_price, source, Decimal(value), unit, note
