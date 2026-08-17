from django.shortcuts import get_object_or_404
from rest_framework import viewsets

from apps.core.mixins import OwnedQuerySetMixin

from .models import Vehicle, VehicleConsumption, VehicleType
from .serializers import VehicleConsumptionSerializer, VehicleSerializer, VehicleTypeSerializer


class VehicleTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VehicleType.objects.filter(is_active=True)
    serializer_class = VehicleTypeSerializer


class VehicleViewSet(OwnedQuerySetMixin, viewsets.ModelViewSet):
    queryset = Vehicle.objects.select_related("vehicle_type", "fuel_type").prefetch_related(
        "consumptions"
    )
    serializer_class = VehicleSerializer


class VehicleConsumptionViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleConsumptionSerializer

    def get_vehicle(self):
        return get_object_or_404(
            Vehicle, pk=self.kwargs["vehicle_pk"], owner=self.request.user
        )

    def get_queryset(self):
        return VehicleConsumption.objects.filter(vehicle=self.get_vehicle())

    def perform_create(self, serializer):
        serializer.save(vehicle=self.get_vehicle())
