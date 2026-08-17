import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelType
from apps.maintenance.models import MaintenanceRecord, MaintenanceType
from apps.vehicles.models import Vehicle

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
def vehicle(user):
    gasoline = FuelType.objects.get(code="gasolina")
    return Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)


def test_maintenance_types_are_seeded():
    assert MaintenanceType.objects.filter(code="aceite").exists()
    assert MaintenanceType.objects.get(code="aceite").default_interval_km == 5000


def test_create_maintenance_record_with_catalog_type(authed_client, vehicle):
    oil = MaintenanceType.objects.get(code="aceite")
    response = authed_client.post(
        reverse("vehicle-maintenance-records-list", args=[vehicle.id]),
        {
            "maintenance_type": oil.id,
            "date": "2026-01-15",
            "odometer_km": "50000",
            "cost": "50.00",
            "workshop": "Taller Central",
        },
        format="json",
    )
    assert response.status_code == 201
    assert response.data["cost"] == "50.00"


def test_create_maintenance_record_requires_type_or_service(authed_client, vehicle):
    response = authed_client.post(
        reverse("vehicle-maintenance-records-list", args=[vehicle.id]),
        {"date": "2026-01-15", "odometer_km": "50000", "cost": "50.00"},
        format="json",
    )
    assert response.status_code == 400


def test_create_maintenance_record_with_free_text_service(authed_client, vehicle):
    response = authed_client.post(
        reverse("vehicle-maintenance-records-list", args=[vehicle.id]),
        {
            "service": "Reparación de aire acondicionado",
            "date": "2026-01-15",
            "odometer_km": "50000",
            "cost": "80.00",
        },
        format="json",
    )
    assert response.status_code == 201


def test_maintenance_cost_per_km_from_two_records(authed_client, vehicle):
    oil = MaintenanceType.objects.get(code="aceite")
    MaintenanceRecord.objects.create(
        vehicle=vehicle, maintenance_type=oil, date="2026-01-01", odometer_km="10000", cost="50.00"
    )
    MaintenanceRecord.objects.create(
        vehicle=vehicle, maintenance_type=oil, date="2026-06-01", odometer_km="15000", cost="50.00"
    )
    response = authed_client.get(
        reverse("vehicle-maintenance-cost-per-km", args=[vehicle.id])
    )
    assert response.status_code == 200
    assert response.data["total_cost"] == "100.00"
    assert response.data["odometer_span_km"] == "5000.0"
    assert response.data["cost_per_km"] == "0.020"


def test_maintenance_cost_per_km_with_single_record_is_null(authed_client, vehicle):
    oil = MaintenanceType.objects.get(code="aceite")
    MaintenanceRecord.objects.create(
        vehicle=vehicle, maintenance_type=oil, date="2026-01-01", odometer_km="10000", cost="50.00"
    )
    response = authed_client.get(
        reverse("vehicle-maintenance-cost-per-km", args=[vehicle.id])
    )
    assert response.status_code == 200
    assert response.data["cost_per_km"] is None


def test_maintenance_records_isolated_per_user(authed_client, vehicle):
    other = User.objects.create_user(username="other", password="S3curePass!")
    client = APIClient()
    client.force_authenticate(user=other)
    response = client.get(reverse("vehicle-maintenance-records-list", args=[vehicle.id]))
    assert response.status_code == 404
