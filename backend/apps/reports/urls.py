from django.urls import path

from .views import TripsExportView

urlpatterns = [
    path("reports/trips/export/", TripsExportView.as_view(), name="reports-trips-export"),
]
