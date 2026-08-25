from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelLog, FuelType
from apps.vehicles.models import Vehicle, VehicleConsumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def gasoline():
    return FuelType.objects.get(code="gasolina")


@pytest.fixture
def electricity():
    return FuelType.objects.get(code="electricidad")


@pytest.fixture
def hybrid():
    return FuelType.objects.get(code="hibrido")


@pytest.fixture
def user():
    return User.objects.create_user(username="brandon", password="S3curePass!")


@pytest.fixture
def authed_client(client, user):
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def vehicle(user, gasoline):
    return Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)


@pytest.fixture
def electric_vehicle(user, electricity):
    return Vehicle.objects.create(owner=user, name="Leaf", fuel_type=electricity)


@pytest.fixture
def hybrid_vehicle(user, hybrid):
    return Vehicle.objects.create(owner=user, name="Prius", fuel_type=hybrid)


def test_create_fuel_log_computes_total_cost(authed_client, vehicle):
    response = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "40", "price_per_liter": "2.80", "full_tank": True},
    )
    assert response.status_code == 201, response.data
    assert response.data["total_cost"] == "112.00"


def test_fuel_log_isolated_per_user(client, gasoline):
    alice = User.objects.create_user(username="alice", password="S3curePass!")
    bob = User.objects.create_user(username="bob", password="S3curePass!")
    vehicle = Vehicle.objects.create(owner=alice, name="Alice Car", fuel_type=gasoline)

    client.force_authenticate(user=bob)
    response = client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "40", "price_per_liter": "2.80"},
    )
    assert response.status_code == 404


def test_real_consumption_computed_from_two_full_tanks(authed_client, vehicle):
    # section 48 worked example: 50000 -> 50500, 40L -> 12.5 km/L
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "35", "price_per_liter": "2.80", "full_tank": True},
    )
    response = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50500", "liters": "40", "price_per_liter": "2.80", "full_tank": True},
    )
    assert response.status_code == 201, response.data

    real = VehicleConsumption.objects.get(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    )
    assert real.value == Decimal("12.5000")
    assert real.unit == "km_per_liter"


def test_real_consumption_sums_partial_fills_between_full_tanks(authed_client, vehicle):
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "35", "price_per_liter": "2.80", "full_tank": True},
    )
    # partial top-up in between — must be counted towards liters used
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50250", "liters": "10", "price_per_liter": "2.80", "full_tank": False},
    )
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50500", "liters": "30", "price_per_liter": "2.80", "full_tank": True},
    )

    real = VehicleConsumption.objects.get(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    )
    # distance 500km / (10 + 30) liters = 12.5 km/L
    assert real.value == Decimal("12.5000")


def test_real_consumption_uses_kwh_unit_for_electric_vehicle(authed_client, electric_vehicle):
    # section 27: an electric vehicle's "fuel log" entries represent kWh
    # charged, not liters — the auto-computed real consumption must be
    # labeled km_per_kwh, not km_per_liter, or it silently mislabels the
    # unit for every downstream calculation that reads it.
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[electric_vehicle.id]),
        {"odometer_km": "10000", "liters": "30", "price_per_liter": "0.20", "full_tank": True},
    )
    response = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[electric_vehicle.id]),
        {"odometer_km": "10150", "liters": "25", "price_per_liter": "0.20", "full_tank": True},
    )
    assert response.status_code == 201, response.data

    real = VehicleConsumption.objects.get(
        vehicle=electric_vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    )
    # 150 km / 25 kWh = 6.0 km/kWh
    assert real.value == Decimal("6.0000")
    assert real.unit == "km_per_kwh"


def test_real_consumption_uses_liter_unit_for_hybrid_vehicle(authed_client, hybrid_vehicle):
    # Design decision (section 27): a (non-plug-in) hybrid still fills up
    # with liquid fuel, so its auto-computed real consumption from
    # FuelLog stays km_per_liter, same as a combustion vehicle. Owners of
    # a plug-in hybrid who also want to track electric-side consumption
    # can add a manual km/kWh entry through the consumption endpoint.
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[hybrid_vehicle.id]),
        {"odometer_km": "20000", "liters": "30", "price_per_liter": "2.80", "full_tank": True},
    )
    response = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[hybrid_vehicle.id]),
        {"odometer_km": "20600", "liters": "40", "price_per_liter": "2.80", "full_tank": True},
    )
    assert response.status_code == 201, response.data

    real = VehicleConsumption.objects.get(
        vehicle=hybrid_vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    )
    assert real.unit == "km_per_liter"


def test_no_real_consumption_with_single_full_tank(authed_client, vehicle):
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "40", "price_per_liter": "2.80", "full_tank": True},
    )
    assert not VehicleConsumption.objects.filter(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    ).exists()


def test_recompute_ignores_non_full_tank_endpoints(authed_client, vehicle):
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "35", "price_per_liter": "2.80", "full_tank": True},
    )
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50300", "liters": "20", "price_per_liter": "2.80", "full_tank": False},
    )
    # partial fill alone (not full tank) must not produce a computed reading
    assert not VehicleConsumption.objects.filter(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    ).exists()


def test_deleting_fuel_log_recomputes_real_consumption(authed_client, vehicle):
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "35", "price_per_liter": "2.80", "full_tank": True},
    )
    second = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50500", "liters": "40", "price_per_liter": "2.80", "full_tank": True},
    )
    assert VehicleConsumption.objects.filter(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    ).exists()

    authed_client.delete(
        reverse("vehicle-fuel-logs-detail", args=[vehicle.id, second.data["id"]])
    )
    assert not VehicleConsumption.objects.filter(
        vehicle=vehicle, source=VehicleConsumption.Source.REAL, is_computed=True
    ).exists()


def test_manual_real_consumption_untouched_by_recompute(authed_client, vehicle):
    manual = VehicleConsumption.objects.create(
        vehicle=vehicle,
        source=VehicleConsumption.Source.REAL,
        unit="km_per_liter",
        value="13.0000",
        is_computed=False,
    )
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "35", "price_per_liter": "2.80", "full_tank": True},
    )
    authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50500", "liters": "40", "price_per_liter": "2.80", "full_tank": True},
    )

    manual.refresh_from_db()
    assert manual.value == Decimal("13.0000")
    assert (
        VehicleConsumption.objects.filter(
            vehicle=vehicle, source=VehicleConsumption.Source.REAL
        ).count()
        == 2
    )


def test_odometer_cannot_be_negative(authed_client, vehicle):
    response = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "-1", "liters": "40", "price_per_liter": "2.80"},
    )
    assert response.status_code == 400


def test_liters_must_be_positive(authed_client, vehicle):
    response = authed_client.post(
        reverse("vehicle-fuel-logs-list", args=[vehicle.id]),
        {"odometer_km": "50000", "liters": "0", "price_per_liter": "2.80"},
    )
    assert response.status_code == 400
