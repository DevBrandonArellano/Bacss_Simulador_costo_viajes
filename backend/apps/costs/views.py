from django.shortcuts import get_object_or_404
from rest_framework.generics import ListCreateAPIView, RetrieveDestroyAPIView

from apps.trips.models import Trip

from .models import TripAdditionalCost
from .serializers import TripAdditionalCostSerializer


class TripAdditionalCostListCreateView(ListCreateAPIView):
    serializer_class = TripAdditionalCostSerializer

    def _trip(self):
        return get_object_or_404(Trip, pk=self.kwargs["trip_id"], owner=self.request.user)

    def get_queryset(self):
        return TripAdditionalCost.objects.filter(trip=self._trip())

    def perform_create(self, serializer):
        serializer.save(trip=self._trip())


class TripAdditionalCostDetailView(RetrieveDestroyAPIView):
    serializer_class = TripAdditionalCostSerializer

    def get_queryset(self):
        return TripAdditionalCost.objects.filter(trip__owner=self.request.user, trip_id=self.kwargs["trip_id"])
