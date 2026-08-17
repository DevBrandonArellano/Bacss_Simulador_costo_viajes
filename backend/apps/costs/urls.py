from django.urls import path

from .views import TripAdditionalCostDetailView, TripAdditionalCostListCreateView

urlpatterns = [
    path(
        "trips/<int:trip_id>/costs/",
        TripAdditionalCostListCreateView.as_view(),
        name="trip-costs-list",
    ),
    path(
        "trips/<int:trip_id>/costs/<int:pk>/",
        TripAdditionalCostDetailView.as_view(),
        name="trip-costs-detail",
    ),
]
