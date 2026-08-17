from rest_framework import serializers

from apps.fuel.models import FuelType

from .models import Vehicle, VehicleConsumption, VehicleType


class VehicleTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleType
        fields = ["id", "code", "name", "is_active"]


class VehicleConsumptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleConsumption
        fields = ["id", "source", "scenario", "unit", "value", "is_computed", "created_at"]
        read_only_fields = ["id", "is_computed", "created_at"]


class VehicleSerializer(serializers.ModelSerializer):
    consumptions = VehicleConsumptionSerializer(many=True, read_only=True)
    vehicle_type = serializers.PrimaryKeyRelatedField(
        queryset=VehicleType.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    fuel_type = serializers.PrimaryKeyRelatedField(
        queryset=FuelType.objects.filter(is_active=True)
    )

    class Meta:
        model = Vehicle
        fields = [
            "id",
            "name",
            "make",
            "model",
            "year",
            "version",
            "vehicle_type",
            "plate",
            "vin",
            "engine_displacement_l",
            "cylinders",
            "transmission",
            "drivetrain",
            "fuel_type",
            "tank_capacity_l",
            "current_odometer_km",
            "acquisition_date",
            "purchase_price",
            "estimated_current_value",
            "notes",
            "consumptions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
