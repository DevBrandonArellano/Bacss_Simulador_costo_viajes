from decimal import Decimal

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


def _vehicle(owner, name, fuel_type, km_per_liter, purchase_price=None):
    vehicle = Vehicle.objects.create(
        owner=owner, name=name, fuel_type=fuel_type, purchase_price=purchase_price
    )
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value=str(km_per_liter)
    )
    return vehicle


@pytest.fixture
def two_vehicles(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)
    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")

    vehicle_a = _vehicle(user, "Corolla", gasoline, 10, purchase_price="20000")
    vehicle_b = _vehicle(user, "Tucson eficiente", gasoline, 14, purchase_price="25000")

    return {"user": user, "vehicle_a": vehicle_a, "vehicle_b": vehicle_b}


def test_breakeven_from_purchase_price_fields(client, two_vehicles):
    response = client.post(
        reverse("analytics-breakeven"),
        {
            "vehicle_a": {"vehicle_id": two_vehicles["vehicle_a"].id},
            "vehicle_b": {"vehicle_id": two_vehicles["vehicle_b"].id},
        },
        format="json",
    )
    assert response.status_code == 200
    assert response.data["price_difference"] == "5000.00"
    assert response.data["vehicle_a"]["cost_per_km"] == "0.280"
    assert response.data["vehicle_b"]["cost_per_km"] == "0.200"
    assert response.data["savings_per_km"] == "0.080"
    assert Decimal(response.data["breakeven_km"]) == Decimal("5000") / Decimal("0.080")


def test_breakeven_with_explicit_price_difference(client, two_vehicles):
    response = client.post(
        reverse("analytics-breakeven"),
        {
            "vehicle_a": {"vehicle_id": two_vehicles["vehicle_a"].id},
            "vehicle_b": {"vehicle_id": two_vehicles["vehicle_b"].id},
            "price_difference": "1000",
        },
        format="json",
    )
    assert response.status_code == 200
    assert response.data["price_difference"] == "1000.00"
    assert Decimal(response.data["breakeven_km"]) == Decimal("1000") / Decimal("0.080")


def test_breakeven_requires_price_difference_when_purchase_price_missing(client, two_vehicles):
    vehicle_c = _vehicle(two_vehicles["user"], "Sin precio", FuelType.objects.get(code="gasolina"), 12)
    response = client.post(
        reverse("analytics-breakeven"),
        {
            "vehicle_a": {"vehicle_id": two_vehicles["vehicle_a"].id},
            "vehicle_b": {"vehicle_id": vehicle_c.id},
        },
        format="json",
    )
    assert response.status_code == 400


def test_breakeven_rejects_negative_price_difference_from_swapped_vehicles(client, two_vehicles):
    """vehicle_a is the pricier one here (25000 vs 20000) — b - a would be
    negative, which the endpoint rejects instead of silently flipping it."""
    response = client.post(
        reverse("analytics-breakeven"),
        {
            "vehicle_a": {"vehicle_id": two_vehicles["vehicle_b"].id},
            "vehicle_b": {"vehicle_id": two_vehicles["vehicle_a"].id},
        },
        format="json",
    )
    assert response.status_code == 400


def test_breakeven_no_savings_returns_null_breakeven_km(client, two_vehicles):
    """If B doesn't actually save fuel per km, there's no finite point at
    which the extra purchase price pays for itself."""
    vehicle_c = _vehicle(
        two_vehicles["user"],
        "Igual de eficiente pero más cara",
        FuelType.objects.get(code="gasolina"),
        10,
        purchase_price="21000",
    )
    response = client.post(
        reverse("analytics-breakeven"),
        {
            "vehicle_a": {"vehicle_id": two_vehicles["vehicle_a"].id},
            "vehicle_b": {"vehicle_id": vehicle_c.id},
        },
        format="json",
    )
    assert response.status_code == 200
    assert response.data["breakeven_km"] is None


def test_breakeven_isolated_per_user(client, two_vehicles):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client.force_authenticate(user=other)
    response = client.post(
        reverse("analytics-breakeven"),
        {
            "vehicle_a": {"vehicle_id": two_vehicles["vehicle_a"].id},
            "vehicle_b": {"vehicle_id": two_vehicles["vehicle_b"].id},
        },
        format="json",
    )
    assert response.status_code == 400
