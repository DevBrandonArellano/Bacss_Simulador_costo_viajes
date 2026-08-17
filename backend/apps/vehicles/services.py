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

from .models import Vehicle, VehicleConsumption


def resolve_consumption(vehicle: Vehicle, spec: dict):
    """Returns (source, value, unit) for a vehicle given a consumption
    spec dict with either `custom_consumption_value`/`custom_consumption_unit`
    or a `consumption_source` (default: official)."""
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
        return VehicleConsumption.Source.CUSTOM, custom_value, custom_unit

    source = spec.get("consumption_source") or VehicleConsumption.Source.OFFICIAL
    consumption = (
        VehicleConsumption.objects.filter(vehicle=vehicle, source=source)
        .order_by("-created_at")
        .first()
    )
    if consumption is None:
        raise ValidationError(
            {
                "vehicles": (
                    f"El vehículo '{vehicle.name}' no tiene un consumo registrado "
                    f"con fuente '{source}'."
                )
            }
        )
    return source, consumption.value, consumption.unit


def resolve_fuel_profile(owner, vehicle: Vehicle, spec: dict) -> tuple[VehicleFuelProfile, FuelPrice, str, Decimal, str]:
    """Resolves a vehicle + consumption spec into an engine-ready
    `VehicleFuelProfile`, plus the raw (source, value, unit, fuel_price)
    pieces callers need to persist or report back."""
    source, value, unit = resolve_consumption(vehicle, spec)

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
    return profile, fuel_price, source, Decimal(value), unit
