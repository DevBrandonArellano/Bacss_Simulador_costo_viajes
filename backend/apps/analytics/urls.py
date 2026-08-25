from django.urls import path

from .views import (
    BreakEvenView,
    CostByVehicleView,
    DashboardView,
    MonthlyHistoryView,
    ProjectionView,
    ScenarioView,
)

urlpatterns = [
    path("analytics/dashboard/", DashboardView.as_view(), name="analytics-dashboard"),
    path(
        "analytics/monthly-history/",
        MonthlyHistoryView.as_view(),
        name="analytics-monthly-history",
    ),
    path("analytics/by-vehicle/", CostByVehicleView.as_view(), name="analytics-by-vehicle"),
    path("analytics/projection/", ProjectionView.as_view(), name="analytics-projection"),
    path("analytics/breakeven/", BreakEvenView.as_view(), name="analytics-breakeven"),
    path("analytics/scenarios/", ScenarioView.as_view(), name="analytics-scenarios"),
]
