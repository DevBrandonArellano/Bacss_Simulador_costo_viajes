from rest_framework import serializers

from .models import TripAdditionalCost


class TripAdditionalCostSerializer(serializers.ModelSerializer):
    class Meta:
        model = TripAdditionalCost
        fields = ["id", "trip", "category", "name", "amount", "notes", "created_at"]
        read_only_fields = ["id", "trip", "created_at"]
