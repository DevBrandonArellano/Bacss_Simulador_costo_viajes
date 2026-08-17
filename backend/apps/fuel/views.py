from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.mixins import OwnedQuerySetMixin
from apps.vehicles.models import Vehicle

from .models import FuelLog, FuelPrice, FuelType
from .serializers import FuelLogSerializer, FuelPriceSerializer, FuelTypeSerializer
from .services import recompute_real_consumption


class FuelTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """Shared catalog — read-only for all authenticated users."""

    queryset = FuelType.objects.filter(is_active=True)
    serializer_class = FuelTypeSerializer


class FuelPriceViewSet(OwnedQuerySetMixin, viewsets.ModelViewSet):
    queryset = FuelPrice.objects.select_related("fuel_type").all()
    serializer_class = FuelPriceSerializer

    @action(detail=False, methods=["get"])
    def current(self, request):
        fuel_type_id = request.query_params.get("fuel_type")
        if not fuel_type_id:
            return Response({"detail": "fuel_type es requerido."}, status=400)

        price = FuelPrice.objects.current_for(owner=request.user, fuel_type=fuel_type_id)
        if price is None:
            return Response(
                {"detail": "No hay un precio configurado para este combustible."}, status=404
            )
        return Response(self.get_serializer(price).data)


class FuelLogViewSet(viewsets.ModelViewSet):
    serializer_class = FuelLogSerializer

    def get_vehicle(self):
        return get_object_or_404(
            Vehicle, pk=self.kwargs["vehicle_pk"], owner=self.request.user
        )

    def get_queryset(self):
        return FuelLog.objects.filter(vehicle=self.get_vehicle())

    def perform_create(self, serializer):
        instance = serializer.save(vehicle=self.get_vehicle())
        recompute_real_consumption(instance.vehicle)

    def perform_update(self, serializer):
        instance = serializer.save()
        recompute_real_consumption(instance.vehicle)

    def perform_destroy(self, instance):
        vehicle = instance.vehicle
        instance.delete()
        recompute_real_consumption(vehicle)
