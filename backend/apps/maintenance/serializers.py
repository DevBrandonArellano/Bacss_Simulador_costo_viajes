from rest_framework import serializers

from .models import MaintenanceRecord, MaintenanceType


class MaintenanceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceType
        fields = ["id", "code", "name", "default_interval_km"]


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceRecord
        fields = [
            "id",
            "vehicle",
            "maintenance_type",
            "service",
            "date",
            "odometer_km",
            "workshop",
            "cost",
            "parts_cost",
            "labor_cost",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "vehicle", "created_at"]

    def validate(self, attrs):
        maintenance_type = attrs.get(
            "maintenance_type", getattr(self.instance, "maintenance_type", None)
        )
        service = attrs.get("service", getattr(self.instance, "service", ""))
        if not maintenance_type and not service:
            raise serializers.ValidationError(
                "Envía maintenance_type o una descripción en service."
            )
        return attrs
