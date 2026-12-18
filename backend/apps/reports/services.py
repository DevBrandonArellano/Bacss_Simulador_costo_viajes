"""Report/export generation (Fase 28 — docs/ROADMAP.md).

Pure row-building here, separate from rendering: `trip_export_rows` returns
plain dicts, and each format (CSV today, XLSX/PDF as natural extensions)
just decides how to serialize the same rows — section 100 ("no mezclar
cálculo con interfaz")."""
import csv
import io

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from apps.trips.models import Trip
from apps.trips.services import compute_direct_cost

CSV_FIELDNAMES = [
    "fecha",
    "nombre",
    "origen",
    "destino",
    "distancia_km",
    "pct_ciudad",
    "vehiculo",
    "costo_directo",
    "notas",
]


def trip_export_rows(owner) -> list[dict]:
    """One row per trip owned by `owner`, most recent first — same scope
    (`owner=`) and ordering as `TripViewSet` (`OwnedQuerySetMixin`,
    `Trip.Meta.ordering`), so the export always matches what the user sees
    in `/trips`."""
    trips = (
        Trip.objects.filter(owner=owner)
        .select_related("selected_vehicle")
        .prefetch_related("vehicle_results", "additional_costs")
    )
    return [
        {
            "fecha": trip.date.isoformat(),
            "nombre": trip.name,
            "origen": trip.origin,
            "destino": trip.destination,
            "distancia_km": str(trip.total_distance_km),
            "pct_ciudad": "" if trip.city_share_percent is None else str(trip.city_share_percent),
            "vehiculo": trip.selected_vehicle.name if trip.selected_vehicle else "",
            "costo_directo": str(compute_direct_cost(trip)),
            "notas": trip.notes,
        }
        for trip in trips
    ]


def render_trips_csv(owner) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    writer.writerows(trip_export_rows(owner))
    return buffer.getvalue()


XLSX_HEADERS = [
    "Fecha",
    "Nombre",
    "Origen",
    "Destino",
    "Distancia (km)",
    "% ciudad",
    "Vehículo",
    "Costo directo",
    "Notas",
]


def render_trips_xlsx(owner) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Viajes"
    sheet.append(XLSX_HEADERS)
    sheet.freeze_panes = "A2"

    for row in trip_export_rows(owner):
        sheet.append([row[field] for field in CSV_FIELDNAMES])

    for index, header in enumerate(XLSX_HEADERS, start=1):
        column = get_column_letter(index)
        # +2 de margen: ancho fijo por encabezado es suficiente para este
        # reporte (pocas columnas, valores cortos) sin tener que medir el
        # contenido real de cada celda.
        sheet.column_dimensions[column].width = len(header) + 2

    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
