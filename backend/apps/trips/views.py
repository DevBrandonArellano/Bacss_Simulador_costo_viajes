from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.mixins import OwnedQuerySetMixin
from apps.vehicles.models import VehicleConsumption

from .models import Trip
from .serializers import (
    TripCreateSerializer,
    TripDuplicateSerializer,
    TripMetadataUpdateSerializer,
    TripSerializer,
)
from .services import create_trip_with_results


class TripViewSet(OwnedQuerySetMixin, viewsets.ModelViewSet):
    queryset = Trip.objects.prefetch_related("vehicle_results__vehicle").all()

    def get_serializer_class(self):
        if self.action == "create":
            return TripCreateSerializer
        if self.action in ("update", "partial_update"):
            return TripMetadataUpdateSerializer
        if self.action == "duplicate":
            return TripDuplicateSerializer
        return TripSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vehicles_specs = serializer.validated_data.pop("vehicles")
        trip = create_trip_with_results(request.user, serializer.validated_data, vehicles_specs)
        return Response(TripSerializer(trip).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(TripSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def duplicate(self, request, pk=None):
        """Re-run this trip's comparison against the same vehicles/consumption
        sources but current fuel prices — covers both "Duplicar" and
        "Comparar nuevamente" (section 61) in one action."""
        original = self.get_object()

        overrides_serializer = self.get_serializer(data=request.data)
        overrides_serializer.is_valid(raise_exception=True)
        overrides = {
            key: value
            for key, value in overrides_serializer.validated_data.items()
            if value is not None
        }

        trip_data = {
            "name": original.name,
            "date": timezone.localdate(),
            "origin": original.origin,
            "destination": original.destination,
            "one_way_km": original.one_way_km,
            "round_trip": original.round_trip,
            "occurrences": original.occurrences,
            "city_share_percent": original.city_share_percent,
            "notes": original.notes,
        }
        trip_data.update(overrides)

        vehicles_specs = []
        for result in original.vehicle_results.select_related("vehicle"):
            if result.consumption_source == VehicleConsumption.Source.CUSTOM:
                vehicles_specs.append(
                    {
                        "vehicle_id": result.vehicle_id,
                        "custom_consumption_value": result.consumption_value,
                        "custom_consumption_unit": result.consumption_unit,
                    }
                )
            else:
                vehicles_specs.append(
                    {"vehicle_id": result.vehicle_id, "consumption_source": result.consumption_source}
                )

        new_trip = create_trip_with_results(request.user, trip_data, vehicles_specs)
        return Response(TripSerializer(new_trip).data, status=status.HTTP_201_CREATED)
