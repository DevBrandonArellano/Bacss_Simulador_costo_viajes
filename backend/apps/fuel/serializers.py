from rest_framework import serializers

from .models import FuelLog, FuelPrice, FuelType


class FuelTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FuelType
        fields = ["id", "code", "name", "energy_type", "is_active"]


class FuelPriceSerializer(serializers.ModelSerializer):
    fuel_type = serializers.PrimaryKeyRelatedField(
        queryset=FuelType.objects.filter(is_active=True)
    )

    class Meta:
        model = FuelPrice
        fields = ["id", "fuel_type", "price_per_unit", "valid_from", "notes", "created_at"]
        read_only_fields = ["id", "created_at"]


class FuelLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = FuelLog
        fields = [
            "id",
            "date",
            "odometer_km",
            "liters",
            "price_per_liter",
            "total_cost",
            "station",
            "full_tank",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "total_cost", "created_at"]
