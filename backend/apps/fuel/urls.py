from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import FuelLogViewSet, FuelPriceViewSet, FuelTypeViewSet

router = DefaultRouter()
router.register("fuel-types", FuelTypeViewSet, basename="fuel-type")
router.register("fuel-prices", FuelPriceViewSet, basename="fuel-price")

fuel_logs_list = FuelLogViewSet.as_view({"get": "list", "post": "create"})
fuel_logs_detail = FuelLogViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = router.urls + [
    path("vehicles/<int:vehicle_pk>/fuel-logs/", fuel_logs_list, name="vehicle-fuel-logs-list"),
    path(
        "vehicles/<int:vehicle_pk>/fuel-logs/<int:pk>/",
        fuel_logs_detail,
        name="vehicle-fuel-logs-detail",
    ),
]
