from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.vehicles.models import Vehicle

from . import services
from .models import DepreciationRecord, Insurance, Tax
from .serializers import (
    DepreciationRecordSerializer,
    InsuranceSerializer,
    TaxSerializer,
    TcoRequestSerializer,
)


class _OwnedByVehicleViewSet(viewsets.ModelViewSet):
    """Shared nested-under-vehicle CRUD (same pattern as
    VehicleConsumptionViewSet / MaintenanceRecordViewSet)."""

    model = None

    def get_vehicle(self):
        return get_object_or_404(
            Vehicle, pk=self.kwargs["vehicle_pk"], owner=self.request.user
        )

    def get_queryset(self):
        return self.model.objects.filter(vehicle=self.get_vehicle())

    def perform_create(self, serializer):
        serializer.save(vehicle=self.get_vehicle())


class InsuranceViewSet(_OwnedByVehicleViewSet):
    model = Insurance
    serializer_class = InsuranceSerializer


class TaxViewSet(_OwnedByVehicleViewSet):
    model = Tax
    serializer_class = TaxSerializer


class DepreciationRecordViewSet(_OwnedByVehicleViewSet):
    model = DepreciationRecord
    serializer_class = DepreciationRecordSerializer


class TcoView(APIView):
    def get(self, request, vehicle_pk):
        vehicle = get_object_or_404(Vehicle, pk=vehicle_pk, owner=request.user)
        serializer = TcoRequestSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        result = services.total_cost_of_ownership(
            request.user, vehicle, serializer.validated_data["annual_km"]
        )
        return Response(result)
