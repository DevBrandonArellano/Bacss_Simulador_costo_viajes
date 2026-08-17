import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelType
from apps.vehicles.models import Vehicle, VehicleType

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
def car_type():
    return VehicleType.objects.get(code="automovil")


@pytest.fixture
def authed_client(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)
    return client, user


def test_fuel_types_are_seeded():
    codes = set(FuelType.objects.values_list("code", flat=True))
    assert {"gasolina", "diesel", "electricidad", "hibrido"}.issubset(codes)


def test_vehicle_types_are_seeded():
    codes = set(VehicleType.objects.values_list("code", flat=True))
    assert {"automovil", "suv", "camioneta", "motocicleta", "van", "camion"} == codes


def test_create_vehicle(authed_client, gasoline, car_type):
    client, user = authed_client
    response = client.post(
        reverse("vehicle-list"),
        {
            "name": "Corolla",
            "make": "Toyota",
            "model": "Corolla",
            "fuel_type": gasoline.id,
            "vehicle_type": car_type.id,
        },
    )
    assert response.status_code == 201, response.data
    vehicle = Vehicle.objects.get(name="Corolla")
    assert vehicle.owner == user
    assert vehicle.fuel_type == gasoline


def test_vehicles_require_authentication(client):
    response = client.get(reverse("vehicle-list"))
    assert response.status_code in (401, 403)


def test_vehicle_list_is_isolated_per_user(client, gasoline):
    alice = User.objects.create_user(username="alice", password="S3curePass!")
    bob = User.objects.create_user(username="bob", password="S3curePass!")
    Vehicle.objects.create(owner=alice, name="Alice Car", fuel_type=gasoline)
    Vehicle.objects.create(owner=bob, name="Bob Car", fuel_type=gasoline)

    client.force_authenticate(user=alice)
    response = client.get(reverse("vehicle-list"))
    names = [v["name"] for v in response.data["results"]]
    assert names == ["Alice Car"]


def test_vehicle_detail_not_visible_to_other_user(client, gasoline):
    alice = User.objects.create_user(username="alice", password="S3curePass!")
    bob = User.objects.create_user(username="bob", password="S3curePass!")
    vehicle = Vehicle.objects.create(owner=alice, name="Alice Car", fuel_type=gasoline)

    client.force_authenticate(user=bob)
    response = client.get(reverse("vehicle-detail", args=[vehicle.id]))
    assert response.status_code == 404


def test_negative_odometer_rejected(authed_client, gasoline):
    client, _ = authed_client
    response = client.post(
        reverse("vehicle-list"),
        {"name": "Corolla", "fuel_type": gasoline.id, "current_odometer_km": -10},
    )
    assert response.status_code == 400


def test_add_consumption_to_own_vehicle(authed_client, gasoline):
    client, user = authed_client
    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)

    response = client.post(
        reverse("vehicle-consumptions-list", args=[vehicle.id]),
        {"source": "official", "unit": "km_per_liter", "value": "14.0"},
    )
    assert response.status_code == 201, response.data
    assert vehicle.consumptions.count() == 1


def test_cannot_add_consumption_to_other_users_vehicle(client, gasoline):
    alice = User.objects.create_user(username="alice", password="S3curePass!")
    bob = User.objects.create_user(username="bob", password="S3curePass!")
    vehicle = Vehicle.objects.create(owner=alice, name="Alice Car", fuel_type=gasoline)

    client.force_authenticate(user=bob)
    response = client.post(
        reverse("vehicle-consumptions-list", args=[vehicle.id]),
        {"source": "official", "unit": "km_per_liter", "value": "14.0"},
    )
    assert response.status_code == 404


def test_consumption_value_must_be_positive(authed_client, gasoline):
    client, user = authed_client
    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)

    response = client.post(
        reverse("vehicle-consumptions-list", args=[vehicle.id]),
        {"source": "official", "unit": "km_per_liter", "value": "0"},
    )
    assert response.status_code == 400


def test_fuel_type_catalog_is_readable(authed_client):
    client, _ = authed_client
    response = client.get(reverse("fuel-type-list"))
    assert response.status_code == 200
    codes = {item["code"] for item in response.data["results"]}
    assert "gasolina" in codes


def test_vehicle_type_catalog_is_readable(authed_client):
    client, _ = authed_client
    response = client.get(reverse("vehicle-type-list"))
    assert response.status_code == 200
    codes = {item["code"] for item in response.data["results"]}
    assert "automovil" in codes
