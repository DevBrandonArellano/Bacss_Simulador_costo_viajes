"""Root API router — each app plugs in its own endpoints here as it's
implemented (section 8 of the architecture plan)."""
from django.urls import include, path

urlpatterns = [
    path("auth/", include("apps.accounts.urls")),
    path("", include("apps.vehicles.urls")),
    path("", include("apps.fuel.urls")),
    path("", include("apps.trips.urls")),
    path("", include("apps.costs.urls")),
    path("", include("apps.maintenance.urls")),
    path("", include("apps.ownership.urls")),
    path("", include("apps.analytics.urls")),
    path("", include("apps.reports.urls")),
]
