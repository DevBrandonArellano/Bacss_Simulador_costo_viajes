import io
from decimal import Decimal

import pytest
from openpyxl import load_workbook

from apps.accounts.models import User
from apps.costs.models import TripAdditionalCost
from apps.fuel.models import FuelPrice, FuelType
from apps.reports.services import CSV_FIELDNAMES, XLSX_HEADERS, render_trips_csv, render_trips_xlsx, trip_export_rows
from apps.trips.services import create_trip_with_results
from apps.vehicles.models import Vehicle, VehicleConsumption

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner():
    return User.objects.create_user(username="brandon", password="S3curePass!")


@pytest.fixture
def other_owner():
    return User.objects.create_user(username="otro", password="S3curePass!")


def _make_vehicle(owner, name="Corolla", km_per_liter="14"):
    gasoline = FuelType.objects.get(code="gasolina")
    FuelPrice.objects.filter(owner=owner, fuel_type=gasoline).delete()
    FuelPrice.objects.create(owner=owner, fuel_type=gasoline, price_per_unit="2.00")
    vehicle = Vehicle.objects.create(owner=owner, name=name, fuel_type=gasoline)
    VehicleConsumption.objects.create(
        vehicle=vehicle, source="official", unit="km_per_liter", value=km_per_liter
    )
    return vehicle


def _make_trip(owner, vehicle, **overrides):
    trip_data = {
        "name": "Quito - Ibarra",
        "origin": "Quito",
        "destination": "Ibarra",
        "one_way_km": Decimal("100"),
        "round_trip": False,
        "occurrences": 1,
    }
    trip_data.update(overrides)
    return create_trip_with_results(owner, trip_data, [{"vehicle_id": vehicle.id}])


def test_trip_export_rows_incluye_costo_directo_con_costos_adicionales(owner):
    vehicle = _make_vehicle(owner)
    trip = _make_trip(owner, vehicle)
    TripAdditionalCost.objects.create(trip=trip, category="toll", amount="5.00")

    rows = trip_export_rows(owner)

    assert len(rows) == 1
    row = rows[0]
    assert row["vehiculo"] == "Corolla"
    # 100km / 14 km/L * 2.00 = 14.29 (redondeado) de combustible + 5.00 de peaje
    assert row["costo_directo"] == "19.29"
    assert row["origen"] == "Quito"
    assert row["destino"] == "Ibarra"


def test_trip_export_rows_nunca_incluye_viajes_de_otro_usuario(owner, other_owner):
    vehicle = _make_vehicle(owner)
    _make_trip(owner, vehicle)

    other_vehicle = _make_vehicle(other_owner, name="Ajeno")
    _make_trip(other_owner, other_vehicle, name="Viaje ajeno")

    rows = trip_export_rows(owner)

    assert len(rows) == 1
    assert all(row["nombre"] != "Viaje ajeno" for row in rows)


def test_render_trips_csv_tiene_encabezado_y_una_linea_por_viaje(owner):
    vehicle = _make_vehicle(owner)
    _make_trip(owner, vehicle)
    _make_trip(owner, vehicle, name="Segundo viaje", origin="Cuenca", destination="Loja")

    csv_content = render_trips_csv(owner)
    lines = csv_content.strip().splitlines()

    assert lines[0] == ",".join(CSV_FIELDNAMES)
    assert len(lines) == 1 + 2  # encabezado + 2 viajes


def test_render_trips_csv_sin_viajes_solo_tiene_encabezado(owner):
    csv_content = render_trips_csv(owner)

    assert csv_content.strip().splitlines() == [",".join(CSV_FIELDNAMES)]


def test_render_trips_xlsx_tiene_encabezado_y_una_fila_por_viaje(owner):
    vehicle = _make_vehicle(owner)
    _make_trip(owner, vehicle)
    TripAdditionalCost.objects.create(trip=_make_trip(owner, vehicle, name="Con peaje"), category="toll", amount="5.00")

    workbook = load_workbook(io.BytesIO(render_trips_xlsx(owner)))
    sheet = workbook.active

    rows = list(sheet.iter_rows(values_only=True))
    assert rows[0] == tuple(XLSX_HEADERS)
    assert len(rows) == 1 + 2  # encabezado + 2 viajes
    assert sheet.title == "Viajes"


def test_render_trips_xlsx_sin_viajes_solo_tiene_encabezado(owner):
    workbook = load_workbook(io.BytesIO(render_trips_xlsx(owner)))
    sheet = workbook.active

    rows = list(sheet.iter_rows(values_only=True))
    assert rows == [tuple(XLSX_HEADERS)]


def test_export_incluye_porcentaje_ciudad(owner):
    vehicle = _make_vehicle(owner)
    _make_trip(owner, vehicle, name="Con perfil", city_share_percent=30)
    _make_trip(owner, vehicle, name="Sin perfil")

    by_name = {row["nombre"]: row for row in trip_export_rows(owner)}

    assert by_name["Con perfil"]["pct_ciudad"] == "30"
    assert by_name["Sin perfil"]["pct_ciudad"] == ""
    assert "pct_ciudad" in CSV_FIELDNAMES
    assert "% ciudad" in XLSX_HEADERS
