from datetime import date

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


def _make_vehicle_with_consumption(owner, name, fuel_type, km_per_liter):
    vehicle = Vehicle.objects.create(owner=owner, name=name, fuel_type=fuel_type)
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value=str(km_per_liter)
    )
    return vehicle


def _previous_month(today: date) -> date:
    if today.month == 1:
        return date(today.year - 1, 12, min(today.day, 28))
    return date(today.year, today.month - 1, min(today.day, 28))


@pytest.fixture
def fleet_with_trips(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)

    gasoline = FuelType.objects.get(code="gasolina")
    diesel = FuelType.objects.get(code="diesel")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.80")
    FuelPrice.objects.create(owner=user, fuel_type=diesel, price_per_unit="1.75")

    corolla = _make_vehicle_with_consumption(user, "Corolla", gasoline, "14")
    dmax = _make_vehicle_with_consumption(user, "D-Max", diesel, "10")

    today = date.today()
    last_month = _previous_month(today)

    # this month: 100km, D-Max is cheaper (10L * 1.75 = 17.50 vs 20.00)
    client.post(
        reverse("trip-list"),
        {
            "origin": "A",
            "destination": "B",
            "one_way_km": "100",
            "date": today.isoformat(),
            "vehicles": [{"vehicle_id": corolla.id}, {"vehicle_id": dmax.id}],
        },
        format="json",
    )
    # last month: 50km with the Corolla explicitly selected
    client.post(
        reverse("trip-list"),
        {
            "origin": "C",
            "destination": "D",
            "one_way_km": "50",
            "date": last_month.isoformat(),
            "selected_vehicle_id": corolla.id,
            "vehicles": [{"vehicle_id": corolla.id}, {"vehicle_id": dmax.id}],
        },
        format="json",
    )

    return {"user": user, "corolla": corolla, "dmax": dmax, "today": today, "last_month": last_month}


def test_dashboard_current_month(client, fleet_with_trips):
    client.force_authenticate(user=fleet_with_trips["user"])
    response = client.get(reverse("analytics-dashboard"))
    assert response.status_code == 200
    assert response.data["vehicles_count"] == 2
    assert response.data["trips_count"] == 1
    assert response.data["km"] == "100.00"
    assert response.data["fuel"] == "10.0000"
    assert response.data["spend"] == "17.50"
    assert response.data["cost_per_km"] == "0.175"


def test_dashboard_specific_past_month(client, fleet_with_trips):
    client.force_authenticate(user=fleet_with_trips["user"])
    last_month = fleet_with_trips["last_month"]
    response = client.get(
        reverse("analytics-dashboard"), {"year": last_month.year, "month": last_month.month}
    )
    assert response.status_code == 200
    assert response.data["trips_count"] == 1
    assert response.data["km"] == "50.00"
    # Corolla explicitly selected: 50/14 * 2.80 = 10.00
    assert response.data["spend"] == "10.00"


def test_dashboard_empty_month_returns_zeros(client, fleet_with_trips):
    client.force_authenticate(user=fleet_with_trips["user"])
    response = client.get(reverse("analytics-dashboard"), {"year": 2020, "month": 1})
    assert response.status_code == 200
    assert response.data["trips_count"] == 0
    assert response.data["km"] == "0.00"
    assert response.data["spend"] == "0.00"


def test_monthly_history_includes_both_months(client, fleet_with_trips):
    client.force_authenticate(user=fleet_with_trips["user"])
    response = client.get(reverse("analytics-monthly-history"), {"months": 3})
    assert response.status_code == 200
    assert len(response.data) == 3

    by_month = {row["month"]: row for row in response.data}
    today = fleet_with_trips["today"]
    last_month = fleet_with_trips["last_month"]
    current_key = f"{today.year:04d}-{today.month:02d}"
    last_key = f"{last_month.year:04d}-{last_month.month:02d}"

    assert by_month[current_key]["spend"] == "17.50"
    assert by_month[last_key]["spend"] == "10.00"


def test_cost_by_vehicle(client, fleet_with_trips):
    client.force_authenticate(user=fleet_with_trips["user"])
    response = client.get(reverse("analytics-by-vehicle"))
    assert response.status_code == 200

    by_id = {row["vehicle_id"]: row for row in response.data}
    dmax = fleet_with_trips["dmax"]
    corolla = fleet_with_trips["corolla"]
    assert by_id[dmax.id]["spend"] == "17.50"
    assert by_id[dmax.id]["trips_count"] == 1
    assert by_id[corolla.id]["spend"] == "10.00"
    assert by_id[corolla.id]["trips_count"] == 1


def test_dashboard_isolated_per_user(client, fleet_with_trips):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client.force_authenticate(user=other)
    response = client.get(reverse("analytics-dashboard"))
    assert response.status_code == 200
    assert response.data["vehicles_count"] == 0
    assert response.data["trips_count"] == 0
