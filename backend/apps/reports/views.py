from django.http import HttpResponse
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView

from . import services

XLSX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class TripsExportView(APIView):
    """`GET /api/reports/trips/export/?export_format=csv|xlsx` — historial de
    viajes del usuario autenticado (Fase 28; PDF queda deliberadamente sin
    implementar, ver `requirements.txt`). `IsAuthenticated` es el default
    global de DRF (`config/settings.py`), así que un request sin sesión ya
    recibe 401/403 antes de llegar aquí — sin eso, exportar sería leer datos
    de cualquiera.

    El parámetro se llama `export_format`, no `format`: DRF reserva
    `?format=` para su propia negociación de contenido
    (`URL_FORMAT_OVERRIDE`) — usarlo aquí hacía que el content negotiation
    de DRF interceptara el request antes de llegar a esta vista y devolviera
    404 para cualquier valor sin renderer registrado (p.ej. "csv"), en vez
    de dejar que esta vista decida.
    """

    def get(self, request):
        export_format = request.query_params.get("export_format", "csv")

        if export_format == "csv":
            content = services.render_trips_csv(request.user)
            response = HttpResponse(content, content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = 'attachment; filename="viajes.csv"'
            return response

        if export_format == "xlsx":
            content = services.render_trips_xlsx(request.user)
            response = HttpResponse(content, content_type=XLSX_CONTENT_TYPE)
            response["Content-Disposition"] = 'attachment; filename="viajes.xlsx"'
            return response

        raise ValidationError({"export_format": f"Formato no soportado: '{export_format}'. Usa 'csv' o 'xlsx'."})
