from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import MaintenanceCostPerKmView, MaintenanceRecordViewSet, MaintenanceTypeViewSet

router = DefaultRouter()
router.register("maintenance-types", MaintenanceTypeViewSet, basename="maintenance-type")

records_list = MaintenanceRecordViewSet.as_view({"get": "list", "post": "create"})
records_detail = MaintenanceRecordViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = router.urls + [
    path(
        "vehicles/<int:vehicle_pk>/maintenance-records/",
        records_list,
        name="vehicle-maintenance-records-list",
    ),
    path(
        "vehicles/<int:vehicle_pk>/maintenance-records/<int:pk>/",
        records_detail,
        name="vehicle-maintenance-records-detail",
    ),
    path(
        "vehicles/<int:vehicle_pk>/maintenance-cost-per-km/",
        MaintenanceCostPerKmView.as_view(),
        name="vehicle-maintenance-cost-per-km",
    ),
]
