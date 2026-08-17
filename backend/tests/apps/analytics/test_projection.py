import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelPrice, FuelType
from apps.vehicles.models import Vehicle, VehicleConsumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def corolla(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)

    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")

    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value="14"
    )
    return {"user": user, "vehicle": vehicle}


def test_projection_from_flat_monthly_distance(client, corolla):
    response = client.post(
        reverse("analytics-projection"),
        {"vehicle_id": corolla["vehicle"].id, "distance_km_per_month": "2000"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["monthly"]["cost"] == "400.00"
    assert response.data["monthly"]["fuel_required"] == "142.8571"
    assert response.data["annual"]["cost"] == "4800.00"


def test_projection_from_recurring_route_frequency(client, corolla):
    response = client.post(
        reverse("analytics-projection"),
        {
            "vehicle_id": corolla["vehicle"].id,
            "one_way_km": "15",
            "round_trip": True,
            "occurrences_per_month": 22,
        },
        format="json",
    )
    assert response.status_code == 200
    assert response.data["monthly"]["distance_km"] == "660.00"
    assert response.data["monthly"]["cost"] == "132.00"
    assert response.data["annual"]["cost"] == "1584.00"


def test_projection_rejects_both_flat_and_frequency(client, corolla):
    response = client.post(
        reverse("analytics-projection"),
        {
            "vehicle_id": corolla["vehicle"].id,
            "distance_km_per_month": "2000",
            "one_way_km": "15",
            "occurrences_per_month": 22,
        },
        format="json",
    )
    assert response.status_code == 400


def test_projection_rejects_neither_flat_nor_frequency(client, corolla):
    response = client.post(
        reverse("analytics-projection"),
        {"vehicle_id": corolla["vehicle"].id},
        format="json",
    )
    assert response.status_code == 400


def test_projection_unknown_vehicle_is_rejected(client, corolla):
    response = client.post(
        reverse("analytics-projection"),
        {"vehicle_id": 999999, "distance_km_per_month": "2000"},
        format="json",
    )
    assert response.status_code == 400


def test_projection_isolated_per_user(client, corolla):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client.force_authenticate(user=other)
    response = client.post(
        reverse("analytics-projection"),
        {"vehicle_id": corolla["vehicle"].id, "distance_km_per_month": "2000"},
        format="json",
    )
    assert response.status_code == 400
