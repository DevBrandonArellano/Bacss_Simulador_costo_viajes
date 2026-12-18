from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.accounts.models import User
from apps.fuel.models import FuelType
from apps.vehicles.models import Vehicle, VehicleConsumption
from apps.vehicles.services import resolve_consumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def vehicle():
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    gasoline = FuelType.objects.get(code="gasolina")
    return Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)


def _reading(vehicle, scenario, value, unit="km_per_liter", source="official", minutes_ago=0):
    reading = VehicleConsumption.objects.create(
        vehicle=vehicle, source=source, scenario=scenario, unit=unit, value=str(value)
    )
    # Explicit timestamps so "most recent" never depends on clock resolution.
    VehicleConsumption.objects.filter(pk=reading.pk).update(
        created_at=timezone.now() - timedelta(minutes=minutes_ago)
    )
    return reading


def test_no_profile_prefers_mixed_over_newer_scenario_reading(vehicle):
    _reading(vehicle, "mixed", "12", minutes_ago=10)
    _reading(vehicle, "highway", "16", minutes_ago=1)
    source, value, unit, note = resolve_consumption(vehicle, {})
    assert (source, value, unit, note) == ("official", Decimal("12"), "km_per_liter", "")


def test_no_profile_falls_back_to_unlabeled_reading(vehicle):
    _reading(vehicle, "", "13", minutes_ago=10)
    _reading(vehicle, "highway", "16", minutes_ago=1)
    assert resolve_consumption(vehicle, {})[1] == Decimal("13")


def test_no_profile_falls_back_to_most_recent_any_scenario(vehicle):
    _reading(vehicle, "urban", "10", minutes_ago=10)
    _reading(vehicle, "highway", "16", minutes_ago=1)
    assert resolve_consumption(vehicle, {})[1] == Decimal("16")


def test_profile_blends_urban_and_highway(vehicle):
    _reading(vehicle, "urban", "10")
    _reading(vehicle, "highway", "16")
    assert resolve_consumption(vehicle, {}, 30) == (
        "official",
        Decimal("13.5593"),
        "km_per_liter",
        "",
    )


def test_profile_falls_back_to_mixed_with_note(vehicle):
    _reading(vehicle, "urban", "10")
    _reading(vehicle, "mixed", "12")
    source, value, unit, note = resolve_consumption(vehicle, {}, 30)
    assert value == Decimal("11.3208")
    assert unit == "km_per_liter"
    assert note == "Usó consumo mixto en lugar de carretera"


def test_profile_falls_back_to_general_for_both_with_joined_notes(vehicle):
    _reading(vehicle, "", "13")
    source, value, unit, note = resolve_consumption(vehicle, {}, 30)
    assert value == Decimal("13.0000")
    assert note == "Usó consumo general en lugar de urbano; Usó consumo general en lugar de carretera"


def test_zero_percent_city_only_needs_highway(vehicle):
    _reading(vehicle, "highway", "16")
    assert resolve_consumption(vehicle, {}, 0) == ("official", Decimal("16"), "km_per_liter", "")


def test_hundred_percent_city_only_needs_urban(vehicle):
    _reading(vehicle, "urban", "10")
    assert resolve_consumption(vehicle, {}, 100) == ("official", Decimal("10"), "km_per_liter", "")


def test_profile_uses_requested_source_only(vehicle):
    _reading(vehicle, "urban", "10", source="official")
    _reading(vehicle, "highway", "16", source="official")
    _reading(vehicle, "urban", "8", source="real")
    _reading(vehicle, "highway", "14", source="real")
    value = resolve_consumption(vehicle, {"consumption_source": "real"}, 50)[1]
    # 1 / (0.5/8 + 0.5/14) = 10.1818...
    assert value == Decimal("10.1818")


def test_custom_ignores_profile(vehicle):
    spec = {"custom_consumption_value": Decimal("9"), "custom_consumption_unit": "km_per_liter"}
    assert resolve_consumption(vehicle, spec, 30) == ("custom", Decimal("9"), "km_per_liter", "")


def test_profile_without_any_reading_raises(vehicle):
    with pytest.raises(ValidationError):
        resolve_consumption(vehicle, {}, 30)


def test_incompatible_energy_units_raise_validation_error(vehicle):
    _reading(vehicle, "urban", "10", unit="km_per_liter")
    _reading(vehicle, "highway", "20", unit="kwh_per_100km")
    with pytest.raises(ValidationError) as exc:
        resolve_consumption(vehicle, {}, 30)
    assert "incompatibles" in str(exc.value.detail)


def test_profile_falls_back_to_other_scenario_as_last_resort(vehicle):
    _reading(vehicle, "urban", "10")
    source, value, unit, note = resolve_consumption(vehicle, {}, 30)
    assert value == Decimal("10.0000")
    assert note == "Usó consumo urbano en lugar de carretera"


def test_profile_falls_back_to_highway_for_city_part(vehicle):
    _reading(vehicle, "highway", "16")
    source, value, unit, note = resolve_consumption(vehicle, {}, 100)
    assert (value, note) == (Decimal("16"), "Usó consumo de carretera en lugar de urbano")
