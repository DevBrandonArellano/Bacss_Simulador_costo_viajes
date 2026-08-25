from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.fuel.models import FuelPrice, FuelType
from apps.trips.services import create_trip_with_results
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
def trip(user):
    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.create(owner=user, fuel_type=gasoline, price_per_unit="2.00")
    vehicle = Vehicle.objects.create(owner=user, name="Corolla", fuel_type=gasoline)
    VehicleConsumption.objects.create(vehicle=vehicle, source="official", unit="km_per_liter", value="14")
    return create_trip_with_results(
        user,
        {"name": "Quito - Ibarra", "origin": "Quito", "destination": "Ibarra", "one_way_km": Decimal("100")},
        [{"vehicle_id": vehicle.id}],
    )


def test_export_requiere_autenticacion(client):
    response = client.get(reverse("reports-trips-export"))

    assert response.status_code in (401, 403)


def test_export_devuelve_csv_descargable_por_defecto(authed_client, trip):
    response = authed_client.get(reverse("reports-trips-export"))

    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/csv")
    assert response["Content-Disposition"] == 'attachment; filename="viajes.csv"'

    text = response.content.decode("utf-8")
    assert "Quito" in text
    assert "Ibarra" in text
    assert "Corolla" in text


def test_export_xlsx_devuelve_un_libro_valido(authed_client, trip):
    response = authed_client.get(reverse("reports-trips-export"), {"export_format": "xlsx"})

    assert response.status_code == 200
    assert response["Content-Type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert response["Content-Disposition"] == 'attachment; filename="viajes.xlsx"'

    from io import BytesIO

    from openpyxl import load_workbook

    workbook = load_workbook(BytesIO(response.content))
    rows = list(workbook.active.iter_rows(values_only=True))
    assert any("Quito" in str(cell) for row in rows for cell in row)


def test_export_formato_no_soportado_devuelve_400(authed_client, trip):
    response = authed_client.get(reverse("reports-trips-export"), {"export_format": "pdf"})

    assert response.status_code == 400
