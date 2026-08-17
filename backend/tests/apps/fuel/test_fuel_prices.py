import datetime as dt
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelPrice, FuelType

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def gasoline():
    return FuelType.objects.get(code="gasolina")


@pytest.fixture
def authed_client(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)
    return client, user


def test_create_fuel_price(authed_client, gasoline):
    client, user = authed_client
    response = client.post(
        reverse("fuel-price-list"),
        {"fuel_type": gasoline.id, "price_per_unit": "2.80", "valid_from": "2026-03-01"},
    )
    assert response.status_code == 201, response.data
    price = FuelPrice.objects.get(owner=user)
    assert price.price_per_unit == Decimal("2.8000")


def test_fuel_prices_are_isolated_per_user(client, gasoline):
    alice = User.objects.create_user(username="alice", password="S3curePass!")
    bob = User.objects.create_user(username="bob", password="S3curePass!")
    FuelPrice.objects.create(owner=alice, fuel_type=gasoline, price_per_unit="2.80")
    FuelPrice.objects.create(owner=bob, fuel_type=gasoline, price_per_unit="3.10")

    client.force_authenticate(user=alice)
    response = client.get(reverse("fuel-price-list"))
    assert len(response.data["results"]) == 1
    assert response.data["results"][0]["price_per_unit"] == "2.8000"


def test_negative_price_rejected(authed_client, gasoline):
    client, _ = authed_client
    response = client.post(
        reverse("fuel-price-list"),
        {"fuel_type": gasoline.id, "price_per_unit": "-1", "valid_from": "2026-03-01"},
    )
    assert response.status_code == 400


def test_zero_price_allowed(authed_client, gasoline):
    # section 78 edge case: price 0 must be accepted, not treated as invalid
    client, _ = authed_client
    response = client.post(
        reverse("fuel-price-list"),
        {"fuel_type": gasoline.id, "price_per_unit": "0", "valid_from": "2026-03-01"},
    )
    assert response.status_code == 201


def test_current_price_picks_latest_valid_entry(authed_client, gasoline):
    client, user = authed_client
    FuelPrice.objects.create(
        owner=user, fuel_type=gasoline, price_per_unit="2.80", valid_from=dt.date(2026, 1, 1)
    )
    FuelPrice.objects.create(
        owner=user, fuel_type=gasoline, price_per_unit="2.90", valid_from=dt.date(2026, 2, 1)
    )
    FuelPrice.objects.create(
        owner=user, fuel_type=gasoline, price_per_unit="3.00", valid_from=dt.date(2026, 3, 1)
    )

    response = client.get(reverse("fuel-price-current"), {"fuel_type": gasoline.id})
    assert response.status_code == 200
    assert response.data["price_per_unit"] == "3.0000"


def test_current_price_ignores_future_dated_entries(authed_client, gasoline):
    client, user = authed_client
    FuelPrice.objects.create(
        owner=user, fuel_type=gasoline, price_per_unit="2.80", valid_from=dt.date(2026, 1, 1)
    )
    FuelPrice.objects.create(
        owner=user, fuel_type=gasoline, price_per_unit="9.99", valid_from=dt.date(2099, 1, 1)
    )

    response = client.get(reverse("fuel-price-current"), {"fuel_type": gasoline.id})
    assert response.status_code == 200
    assert response.data["price_per_unit"] == "2.8000"


def test_current_price_missing_returns_404(authed_client, gasoline):
    client, _ = authed_client
    response = client.get(reverse("fuel-price-current"), {"fuel_type": gasoline.id})
    assert response.status_code == 404


def test_current_price_requires_fuel_type_param(authed_client):
    client, _ = authed_client
    response = client.get(reverse("fuel-price-current"))
    assert response.status_code == 400


def test_current_price_is_isolated_per_user(client, gasoline):
    alice = User.objects.create_user(username="alice", password="S3curePass!")
    bob = User.objects.create_user(username="bob", password="S3curePass!")
    FuelPrice.objects.create(owner=bob, fuel_type=gasoline, price_per_unit="99.00")

    client.force_authenticate(user=alice)
    response = client.get(reverse("fuel-price-current"), {"fuel_type": gasoline.id})
    assert response.status_code == 404
