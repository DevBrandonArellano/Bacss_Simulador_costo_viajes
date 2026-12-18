from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelPrice, FuelType
from apps.vehicles.models import Vehicle, VehicleConsumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return User.objects.create_user(username="brandon", password="S3curePass!")


@pytest.fixture
def authed_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def gasoline(user):
    fuel = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=fuel, price_per_unit="2.80")
    return fuel


def _vehicle(owner, fuel, name, urban=None, highway=None):
    vehicle = Vehicle.objects.create(owner=owner, name=name, fuel_type=fuel)
    for minutes_ago, (scenario, value) in enumerate([("urban", urban), ("highway", highway)]):
        if value is None:
            continue
        reading = VehicleConsumption.objects.create(
            vehicle=vehicle, source="official", scenario=scenario, unit="km_per_liter", value=value
        )
        VehicleConsumption.objects.filter(pk=reading.pk).update(
            created_at=timezone.now() - timedelta(minutes=minutes_ago)
        )
    return vehicle


def _post(client, vehicles, **extra):
    payload = {"one_way_km": "100", "round_trip": False, "vehicles": [{"vehicle_id": v.id} for v in vehicles]}
    payload.update(extra)
    return client.post(reverse("trip-list"), payload, format="json")


def test_create_trip_with_profile_weights_consumption(authed_client, user, gasoline):
    corolla = _vehicle(user, gasoline, "Corolla", urban="10", highway="16")
    response = _post(authed_client, [corolla], city_share_percent=30)
    assert response.status_code == 201, response.data
    assert response.data["city_share_percent"] == 30
    result = response.data["vehicle_results"][0]
    assert result["consumption_value"] == "13.5593"
    assert result["consumption_unit"] == "km_per_liter"
    assert result["fuel_cost"] == "20.65"
    assert result["consumption_note"] == ""


def test_profile_changes_ranking(authed_client, user, gasoline):
    a = _vehicle(user, gasoline, "A", urban="8", highway="18")
    b = _vehicle(user, gasoline, "B", urban="12", highway="13")
    city = _post(authed_client, [a, b], city_share_percent=100)
    highway = _post(authed_client, [a, b], city_share_percent=0)
    assert city.data["cheapest_vehicle_id"] == b.id
    assert highway.data["cheapest_vehicle_id"] == a.id


def test_fallback_note_is_returned(authed_client, user, gasoline):
    corolla = _vehicle(user, gasoline, "Corolla", urban="10")
    response = _post(authed_client, [corolla], city_share_percent=30)
    # Sin carretera, mixto ni general: se usa el urbano para todo y se avisa,
    # en vez de romper toda la comparación (solo se falla si la fuente no
    # tiene ningún consumo).
    assert response.status_code == 201, response.data
    result = response.data["vehicle_results"][0]
    assert result["consumption_value"] == "10.0000"
    assert result["consumption_note"] == "Usó consumo urbano en lugar de carretera"

    VehicleConsumption.objects.create(
        vehicle=corolla, source="official", scenario="mixed", unit="km_per_liter", value="12"
    )
    response = _post(authed_client, [corolla], city_share_percent=30)
    assert response.status_code == 201, response.data
    assert response.data["vehicle_results"][0]["consumption_note"] == "Usó consumo mixto en lugar de carretera"


@pytest.mark.parametrize("share", [-1, 101])
def test_city_share_out_of_range_is_400(authed_client, user, gasoline, share):
    corolla = _vehicle(user, gasoline, "Corolla", urban="10", highway="16")
    response = _post(authed_client, [corolla], city_share_percent=share)
    assert response.status_code == 400
    assert "city_share_percent" in response.data


def test_trip_without_profile_keeps_null(authed_client, user, gasoline):
    corolla = _vehicle(user, gasoline, "Corolla", urban="10", highway="16")
    response = _post(authed_client, [corolla])
    assert response.status_code == 201, response.data
    assert response.data["city_share_percent"] is None


def test_duplicate_keeps_profile(authed_client, user, gasoline):
    corolla = _vehicle(user, gasoline, "Corolla", urban="10", highway="16")
    original = _post(authed_client, [corolla], city_share_percent=30)
    response = authed_client.post(reverse("trip-duplicate", args=[original.data["id"]]))
    assert response.status_code == 201, response.data
    assert response.data["city_share_percent"] == 30
    assert response.data["vehicle_results"][0]["consumption_value"] == "13.5593"
