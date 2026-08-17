from django.urls import path

from .views import DepreciationRecordViewSet, InsuranceViewSet, TaxViewSet, TcoView

insurances_list = InsuranceViewSet.as_view({"get": "list", "post": "create"})
insurances_detail = InsuranceViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)
taxes_list = TaxViewSet.as_view({"get": "list", "post": "create"})
taxes_detail = TaxViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)
depreciation_list = DepreciationRecordViewSet.as_view({"get": "list", "post": "create"})
depreciation_detail = DepreciationRecordViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("vehicles/<int:vehicle_pk>/insurances/", insurances_list, name="vehicle-insurances-list"),
    path(
        "vehicles/<int:vehicle_pk>/insurances/<int:pk>/",
        insurances_detail,
        name="vehicle-insurances-detail",
    ),
    path("vehicles/<int:vehicle_pk>/taxes/", taxes_list, name="vehicle-taxes-list"),
    path("vehicles/<int:vehicle_pk>/taxes/<int:pk>/", taxes_detail, name="vehicle-taxes-detail"),
    path(
        "vehicles/<int:vehicle_pk>/depreciation-records/",
        depreciation_list,
        name="vehicle-depreciation-records-list",
    ),
    path(
        "vehicles/<int:vehicle_pk>/depreciation-records/<int:pk>/",
        depreciation_detail,
        name="vehicle-depreciation-records-detail",
    ),
    path("vehicles/<int:vehicle_pk>/tco/", TcoView.as_view(), name="vehicle-tco"),
]
