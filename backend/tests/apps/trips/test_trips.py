from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelPrice, FuelType
from apps.trips.models import Trip
from apps.vehicles.models import Vehicle, VehicleConsumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def gasoline():
    return FuelType.objects.get(code="gasolina")


@pytest.fixture
def diesel():
    return FuelType.objects.get(code="diesel")


@pytest.fixture
def user():
    return User.objects.create_user(username="brandon", password="S3curePass!")


@pytest.fixture
def authed_client(client, user):
    client.force_authenticate(user=user)
    return client


def _make_vehicle_with_consumption(owner, name, fuel_type, km_per_liter):
    vehicle = Vehicle.objects.create(owner=owner, name=name, fuel_type=fuel_type)
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value=str(km_per_liter)
    )
    return vehicle


@pytest.fixture
def quito_ibarra_fleet(user, gasoline, diesel):
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")
    FuelPrice.objects.create(owner=user, fuel_type=diesel, price_per_unit="1.75")

    corolla = _make_vehicle_with_consumption(user, "Corolla", gasoline, "14")
    tucson = _make_vehicle_with_consumption(user, "Tucson", gasoline, "11")
    dmax = _make_vehicle_with_consumption(user, "D-Max", diesel, "10")
    return corolla, tucson, dmax


def test_create_trip_matches_quito_ibarra_comparison(authed_client, quito_ibarra_fleet):
    corolla, tucson, dmax = quito_ibarra_fleet

    response = authed_client.post(
        reverse("trip-list"),
        {
            "name": "Quito - Ibarra",
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "round_trip": False,
            "vehicles": [
                {"vehicle_id": corolla.id},
                {"vehicle_id": tucson.id},
                {"vehicle_id": dmax.id},
            ],
        },
        format="json",
    )
    assert response.status_code == 201, response.data

    results = {r["vehicle"]["id"]: r for r in response.data["vehicle_results"]}
    assert results[corolla.id]["fuel_cost"] == "23.00"
    assert results[tucson.id]["fuel_cost"] == "29.27"
    assert results[dmax.id]["fuel_cost"] == "20.13"

    assert response.data["cheapest_vehicle_id"] == dmax.id
    assert response.data["savings_vs_most_expensive"] == "9.14"
    # selected_vehicle_id defaults to the cheapest one when not specified
    assert response.data["selected_vehicle_id"] == dmax.id

    trip = Trip.objects.get(id=response.data["id"])
    assert trip.total_distance_km == Decimal("115.00")
    assert trip.vehicle_results.count() == 3
    assert trip.selected_vehicle_id == dmax.id


def test_selected_vehicle_can_be_overridden(authed_client, quito_ibarra_fleet):
    corolla, tucson, dmax = quito_ibarra_fleet
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "selected_vehicle_id": corolla.id,
            "vehicles": [
                {"vehicle_id": corolla.id},
                {"vehicle_id": tucson.id},
                {"vehicle_id": dmax.id},
            ],
        },
        format="json",
    )
    assert response.status_code == 201, response.data
    assert response.data["selected_vehicle_id"] == corolla.id
    assert response.data["cheapest_vehicle_id"] == dmax.id


def test_selected_vehicle_must_be_among_compared_vehicles(authed_client, user, gasoline, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    outsider = _make_vehicle_with_consumption(user, "Outsider", gasoline, "20")
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "selected_vehicle_id": outsider.id,
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    assert response.status_code == 400


def test_round_trip_doubles_total_distance(authed_client, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "round_trip": True,
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    assert response.status_code == 201, response.data
    assert response.data["total_distance_km"] == "230.00"


def test_trip_requires_at_least_one_vehicle(authed_client):
    response = authed_client.post(
        reverse("trip-list"),
        {"origin": "Quito", "destination": "Ibarra", "one_way_km": "115", "vehicles": []},
        format="json",
    )
    assert response.status_code == 400


def test_trip_rejects_duplicate_vehicle(authed_client, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}, {"vehicle_id": corolla.id}],
        },
        format="json",
    )
    assert response.status_code == 400


def test_trip_rejects_other_users_vehicle(client, user, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    intruder = User.objects.create_user(username="intruder", password="S3curePass!")
    client.force_authenticate(user=intruder)

    response = client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    assert response.status_code == 400


def test_trip_fails_without_fuel_price(authed_client, user, gasoline):
    vehicle = _make_vehicle_with_consumption(user, "Corolla", gasoline, "14")
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": vehicle.id}],
        },
        format="json",
    )
    assert response.status_code == 400
    assert "precio" in str(response.data).lower()


def test_trip_fails_without_matching_consumption_source(authed_client, user, gasoline):
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")
    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)

    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": vehicle.id, "consumption_source": "real"}],
        },
        format="json",
    )
    assert response.status_code == 400
    assert "consumo" in str(response.data).lower()


def test_trip_accepts_custom_consumption_override(authed_client, user, gasoline):
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")
    vehicle = _make_vehicle_with_consumption(user, "Corolla", gasoline, "14")

    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "200",
            "vehicles": [
                {
                    "vehicle_id": vehicle.id,
                    "custom_consumption_value": "10",
                    "custom_consumption_unit": "km_per_liter",
                }
            ],
        },
        format="json",
    )
    assert response.status_code == 201, response.data
    result = response.data["vehicle_results"][0]
    assert result["consumption_source"] == "custom"
    assert result["fuel_cost"] == "56.00"


def test_trip_list_isolated_per_user(client, user, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    client.force_authenticate(user=user)
    client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )

    other = User.objects.create_user(username="other", password="S3curePass!")
    client.force_authenticate(user=other)
    response = client.get(reverse("trip-list"))
    assert response.data["results"] == []


def test_trip_zero_distance_allowed(authed_client, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Quito",
            "one_way_km": "0",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    assert response.status_code == 201, response.data
    assert response.data["vehicle_results"][0]["fuel_cost"] == "0.00"


def test_edit_trip_metadata(authed_client, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    create_response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    trip_id = create_response.data["id"]

    response = authed_client.patch(
        reverse("trip-detail", args=[trip_id]),
        {"name": "Viaje renombrado", "notes": "una nota"},
        format="json",
    )
    assert response.status_code == 200, response.data
    assert response.data["name"] == "Viaje renombrado"
    assert response.data["notes"] == "una nota"
    # untouched calculation fields survive the edit
    assert response.data["one_way_km"] == "115.00"
    assert len(response.data["vehicle_results"]) == 1


def test_edit_trip_cannot_change_distance(authed_client, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    create_response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    trip_id = create_response.data["id"]

    response = authed_client.patch(
        reverse("trip-detail", args=[trip_id]), {"one_way_km": "999"}, format="json"
    )
    assert response.status_code == 200
    assert response.data["one_way_km"] == "115.00"


def test_edit_trip_isolated_per_user(client, quito_ibarra_fleet, user):
    corolla, _, _ = quito_ibarra_fleet
    client.force_authenticate(user=user)
    create_response = client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    trip_id = create_response.data["id"]

    intruder = User.objects.create_user(username="intruder", password="S3curePass!")
    client.force_authenticate(user=intruder)
    response = client.patch(
        reverse("trip-detail", args=[trip_id]), {"name": "hackeado"}, format="json"
    )
    assert response.status_code == 404


def test_duplicate_trip_recalculates_with_current_price(authed_client, quito_ibarra_fleet, gasoline):
    corolla, _, _ = quito_ibarra_fleet
    create_response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    trip_id = create_response.data["id"]
    assert create_response.data["vehicle_results"][0]["fuel_cost"] == "23.00"

    # gasoline price rises
    FuelPrice.objects.create(owner=corolla.owner, fuel_type=gasoline, price_per_unit="3.50")

    response = authed_client.post(reverse("trip-duplicate", args=[trip_id]))
    assert response.status_code == 201, response.data
    assert response.data["id"] != trip_id
    assert response.data["origin"] == "Quito"
    assert response.data["destination"] == "Ibarra"
    # 115/14 * 3.50 = 28.75
    assert response.data["vehicle_results"][0]["fuel_cost"] == "28.75"

    # the original trip's frozen result is untouched
    original = authed_client.get(reverse("trip-detail", args=[trip_id]))
    assert original.data["vehicle_results"][0]["fuel_cost"] == "23.00"


def test_duplicate_trip_accepts_overrides(authed_client, quito_ibarra_fleet):
    corolla, _, _ = quito_ibarra_fleet
    create_response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    trip_id = create_response.data["id"]

    response = authed_client.post(
        reverse("trip-duplicate", args=[trip_id]), {"one_way_km": "200"}, format="json"
    )
    assert response.status_code == 201, response.data
    assert response.data["one_way_km"] == "200.00"
    assert response.data["total_distance_km"] == "200.00"


def test_duplicate_trip_isolated_per_user(client, quito_ibarra_fleet, user):
    corolla, _, _ = quito_ibarra_fleet
    client.force_authenticate(user=user)
    create_response = client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "115",
            "vehicles": [{"vehicle_id": corolla.id}],
        },
        format="json",
    )
    trip_id = create_response.data["id"]

    intruder = User.objects.create_user(username="intruder", password="S3curePass!")
    client.force_authenticate(user=intruder)
    response = client.post(reverse("trip-duplicate", args=[trip_id]))
    assert response.status_code == 404
