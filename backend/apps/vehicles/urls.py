from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import VehicleConsumptionViewSet, VehicleTypeViewSet, VehicleViewSet

router = DefaultRouter()
router.register("vehicle-types", VehicleTypeViewSet, basename="vehicle-type")
router.register("vehicles", VehicleViewSet, basename="vehicle")

consumptions_list = VehicleConsumptionViewSet.as_view({"get": "list", "post": "create"})
consumptions_detail = VehicleConsumptionViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = router.urls + [
    path(
        "vehicles/<int:vehicle_pk>/consumptions/",
        consumptions_list,
        name="vehicle-consumptions-list",
    ),
    path(
        "vehicles/<int:vehicle_pk>/consumptions/<int:pk>/",
        consumptions_detail,
        name="vehicle-consumptions-detail",
    ),
]
