import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.costs.models import TripAdditionalCost
from apps.fuel.models import FuelPrice, FuelType
from apps.vehicles.models import Vehicle, VehicleConsumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(username="brandon", password="S3curePass!")


@pytest.fixture
def authed_client(client, user):
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def trip(authed_client, user):
    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")
    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value="14"
    )
    response = authed_client.post(
        reverse("trip-list"),
        {
            "origin": "Quito",
            "destination": "Ibarra",
            "one_way_km": "100",
            "vehicles": [{"vehicle_id": vehicle.id}],
        },
        format="json",
    )
    assert response.status_code == 201
    return response.data


def test_create_toll_cost(authed_client, trip):
    response = authed_client.post(
        reverse("trip-costs-list", args=[trip["id"]]),
        {"category": "toll", "name": "Peaje Panamericana", "amount": "1.50"},
        format="json",
    )
    assert response.status_code == 201
    assert response.data["category"] == "toll"
    assert response.data["amount"] == "1.50"


def test_direct_cost_sums_fuel_and_additional_costs(authed_client, trip):
    # fuel_cost for 100km / 14km/L * 2.80 = 20.00
    authed_client.post(
        reverse("trip-costs-list", args=[trip["id"]]),
        {"category": "toll", "name": "Peaje", "amount": "1.50"},
        format="json",
    )
    authed_client.post(
        reverse("trip-costs-list", args=[trip["id"]]),
        {"category": "parking", "name": "Parqueadero centro", "amount": "2.00"},
        format="json",
    )
    response = authed_client.get(reverse("trip-detail", args=[trip["id"]]))
    assert response.status_code == 200
    assert len(response.data["additional_costs"]) == 2
    assert response.data["direct_cost"] == "23.50"


def test_delete_additional_cost(authed_client, trip):
    create = authed_client.post(
        reverse("trip-costs-list", args=[trip["id"]]),
        {"category": "other", "name": "Lavado", "amount": "5.00"},
        format="json",
    )
    cost_id = create.data["id"]
    response = authed_client.delete(reverse("trip-costs-detail", args=[trip["id"], cost_id]))
    assert response.status_code == 204
    assert not TripAdditionalCost.objects.filter(id=cost_id).exists()


def test_costs_isolated_per_user(authed_client, trip):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client = APIClient()
    client.force_authenticate(user=other)

    response = client.post(
        reverse("trip-costs-list", args=[trip["id"]]),
        {"category": "toll", "name": "Peaje", "amount": "1.00"},
        format="json",
    )
    assert response.status_code == 404

    response = client.get(reverse("trip-costs-list", args=[trip["id"]]))
    assert response.status_code == 404
