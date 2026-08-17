from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.vehicles.models import Vehicle

from . import services
from .models import MaintenanceRecord, MaintenanceType
from .serializers import MaintenanceRecordSerializer, MaintenanceTypeSerializer


class MaintenanceTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MaintenanceType.objects.filter(is_active=True)
    serializer_class = MaintenanceTypeSerializer


class MaintenanceRecordViewSet(viewsets.ModelViewSet):
    serializer_class = MaintenanceRecordSerializer

    def get_vehicle(self):
        return get_object_or_404(
            Vehicle, pk=self.kwargs["vehicle_pk"], owner=self.request.user
        )

    def get_queryset(self):
        return MaintenanceRecord.objects.filter(vehicle=self.get_vehicle())

    def perform_create(self, serializer):
        serializer.save(vehicle=self.get_vehicle())


class MaintenanceCostPerKmView(APIView):
    def get(self, request, vehicle_pk):
        vehicle = get_object_or_404(Vehicle, pk=vehicle_pk, owner=request.user)
        return Response(services.maintenance_cost_per_km(vehicle))
