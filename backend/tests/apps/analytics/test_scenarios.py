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


@pytest.fixture
def vehicle_with_profile(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)
    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.00")

    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value="14"
    )
    return {"user": user, "vehicle": vehicle}


def test_scenarios_section_57_flat_distance_returns_three_tiers(client, vehicle_with_profile):
    response = client.post(
        reverse("analytics-scenarios"),
        {
            "vehicle_id": vehicle_with_profile["vehicle"].id,
            "distance_km_per_month": "1000",
            "maintenance_cost_per_km": "0.05",
        },
        format="json",
    )
    assert response.status_code == 200
    assert Decimal(response.data["optimistic"]["total_cost"]) < Decimal(
        response.data["normal"]["total_cost"]
    ) < Decimal(response.data["pessimistic"]["total_cost"])


def test_scenarios_section_57_frequency_distance_matches_flat_equivalent(client, vehicle_with_profile):
    response = client.post(
        reverse("analytics-scenarios"),
        {
            "vehicle_id": vehicle_with_profile["vehicle"].id,
            "one_way_km": "15",
            "round_trip": True,
            "occurrences_per_month": 22,
            "maintenance_cost_per_km": "0.05",
        },
        format="json",
    )
    assert response.status_code == 200
    # 15 km * 2 (round trip) * 22 = 660 km/month
    assert Decimal(response.data["distance_km_per_month"]) == Decimal("660")


def test_scenarios_section_58_defaults_maintenance_to_vehicle_real_cost_per_km(
    client, vehicle_with_profile
):
    from datetime import date

    from apps.maintenance.models import MaintenanceRecord, MaintenanceType

    maintenance_type = MaintenanceType.objects.get(code="aceite")
    vehicle = vehicle_with_profile["vehicle"]
    MaintenanceRecord.objects.create(
        vehicle=vehicle, maintenance_type=maintenance_type, date=date(2026, 1, 1), odometer_km=0, cost="0"
    )
    MaintenanceRecord.objects.create(
        vehicle=vehicle, maintenance_type=maintenance_type, date=date(2026, 6, 1), odometer_km=1000, cost="100"
    )

    response = client.post(
        reverse("analytics-scenarios"),
        {"vehicle_id": vehicle.id, "distance_km_per_month": "1000"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["maintenance_cost_per_km"] == "0.100"


def test_scenarios_section_58_defaults_maintenance_to_zero_without_history(client, vehicle_with_profile):
    response = client.post(
        reverse("analytics-scenarios"),
        {"vehicle_id": vehicle_with_profile["vehicle"].id, "distance_km_per_month": "1000"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["maintenance_cost_per_km"] == "0"


def test_scenarios_isolated_per_user(client, vehicle_with_profile):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client.force_authenticate(user=other)
    response = client.post(
        reverse("analytics-scenarios"),
        {"vehicle_id": vehicle_with_profile["vehicle"].id, "distance_km_per_month": "1000"},
        format="json",
    )
    assert response.status_code == 400
