from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelPrice, FuelType
from apps.maintenance.models import MaintenanceRecord, MaintenanceType
from apps.ownership.models import DepreciationRecord, Insurance, Tax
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
def corolla(user):
    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")
    vehicle = Vehicle.objects.create(
        owner=user,
        name="Corolla",
        fuel_type=gasoline,
        purchase_price="20000",
        current_odometer_km="50000",
    )
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value="14"
    )
    return vehicle


def test_tco_combines_all_cost_categories(authed_client, user, corolla):
    oil = MaintenanceType.objects.get(code="aceite")
    MaintenanceRecord.objects.create(
        vehicle=corolla, maintenance_type=oil, date="2026-01-01", odometer_km="45000", cost="50.00"
    )
    MaintenanceRecord.objects.create(
        vehicle=corolla, maintenance_type=oil, date="2026-06-01", odometer_km="50000", cost="50.00"
    )
    Insurance.objects.create(
        vehicle=corolla, company="Seguros ABC", premium="600.00", periodicity="annual",
        start_date="2026-01-01",
    )
    Tax.objects.create(
        vehicle=corolla, name="Matrícula", amount="150.00", periodicity="annual",
        paid_date="2026-01-01",
    )
    DepreciationRecord.objects.create(vehicle=corolla, date="2026-06-01", estimated_value="15000.00")

    response = authed_client.get(
        reverse("vehicle-tco", args=[corolla.id]), {"annual_km": "12000"}
    )
    assert response.status_code == 200
    data = response.data
    assert data["breakdown"]["fuel"] == "0.200"
    assert data["breakdown"]["maintenance"] == "0.020"
    assert data["breakdown"]["insurance"] == "0.050"
    assert data["breakdown"]["tax"] == "0.013"
    assert data["breakdown"]["depreciation"] == "0.100"
    assert data["total_cost_per_km"] == "0.383"
    assert data["estimated_annual_cost"] == "4596.00"


def test_tco_requires_positive_annual_km(authed_client, corolla):
    response = authed_client.get(reverse("vehicle-tco", args=[corolla.id]), {"annual_km": "0"})
    assert response.status_code == 400


def test_tco_with_no_extra_costs_is_fuel_only(authed_client, corolla):
    response = authed_client.get(
        reverse("vehicle-tco", args=[corolla.id]), {"annual_km": "12000"}
    )
    assert response.status_code == 200
    assert response.data["breakdown"]["fuel"] == "0.200"
    assert response.data["breakdown"]["maintenance"] is None
    assert response.data["breakdown"]["insurance"] == "0.000"
    assert response.data["total_cost_per_km"] == "0.200"


def test_expired_insurance_excluded_from_annual_cost(authed_client, corolla):
    Insurance.objects.create(
        vehicle=corolla, company="Vieja aseguradora", premium="600.00", periodicity="annual",
        start_date="2020-01-01", end_date="2021-01-01",
    )
    response = authed_client.get(
        reverse("vehicle-tco", args=[corolla.id]), {"annual_km": "12000"}
    )
    assert response.status_code == 200
    assert response.data["breakdown"]["insurance"] == "0.000"


def test_tco_isolated_per_user(authed_client, corolla):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client = APIClient()
    client.force_authenticate(user=other)
    response = client.get(reverse("vehicle-tco", args=[corolla.id]), {"annual_km": "12000"})
    assert response.status_code == 404
