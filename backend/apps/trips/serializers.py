from rest_framework import serializers

from apps.costs.serializers import TripAdditionalCostSerializer
from apps.vehicles.models import Vehicle, VehicleConsumption

from .models import Trip, TripVehicleResult


class VehicleMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = ["id", "name"]


class TripVehicleResultSerializer(serializers.ModelSerializer):
    vehicle = VehicleMiniSerializer(read_only=True)

    class Meta:
        model = TripVehicleResult
        fields = [
            "id",
            "vehicle",
            "consumption_source",
            "consumption_value",
            "consumption_unit",
            "price_per_unit_used",
            "fuel_required",
            "fuel_cost",
            "cost_per_km",
        ]


class TripSerializer(serializers.ModelSerializer):
    vehicle_results = TripVehicleResultSerializer(many=True, read_only=True)
    additional_costs = TripAdditionalCostSerializer(many=True, read_only=True)
    selected_vehicle_id = serializers.IntegerField(read_only=True)
    cheapest_vehicle_id = serializers.SerializerMethodField()
    savings_vs_most_expensive = serializers.SerializerMethodField()
    direct_cost = serializers.SerializerMethodField()

    class Meta:
        model = Trip
        fields = [
            "id",
            "name",
            "date",
            "origin",
            "destination",
            "one_way_km",
            "round_trip",
            "occurrences",
            "total_distance_km",
            "notes",
            "vehicle_results",
            "additional_costs",
            "selected_vehicle_id",
            "cheapest_vehicle_id",
            "savings_vs_most_expensive",
            "direct_cost",
            "created_at",
        ]

    def get_cheapest_vehicle_id(self, trip):
        results = list(trip.vehicle_results.all())
        return results[0].vehicle_id if results else None

    def get_savings_vs_most_expensive(self, trip):
        results = list(trip.vehicle_results.all())
        if len(results) < 2:
            return "0.00"
        return str(results[-1].fuel_cost - results[0].fuel_cost)

    def get_direct_cost(self, trip):
        """Fuel cost of the selected vehicle plus tolls/parking/other
        (section 34) — the "costo directo del viaje"."""
        from decimal import Decimal

        from engine.precision import quantize_money

        selected_result = next(
            (r for r in trip.vehicle_results.all() if r.vehicle_id == trip.selected_vehicle_id),
            None,
        )
        fuel_cost = selected_result.fuel_cost if selected_result else Decimal("0")
        extra = sum((c.amount for c in trip.additional_costs.all()), Decimal("0"))
        return str(quantize_money(fuel_cost + extra))


class TripVehicleInputSerializer(serializers.Serializer):
    vehicle_id = serializers.IntegerField()
    consumption_source = serializers.ChoiceField(
        choices=VehicleConsumption.Source.choices,
        required=False,
        default=VehicleConsumption.Source.OFFICIAL,
    )
    custom_consumption_value = serializers.DecimalField(
        max_digits=10, decimal_places=4, required=False, allow_null=True, default=None
    )
    custom_consumption_unit = serializers.ChoiceField(
        choices=VehicleConsumption.UNIT_CHOICES, required=False, allow_null=True, default=None
    )


class TripCreateSerializer(serializers.ModelSerializer):
    vehicles = TripVehicleInputSerializer(many=True, write_only=True)
    selected_vehicle_id = serializers.IntegerField(required=False, allow_null=True, default=None)

    class Meta:
        model = Trip
        fields = [
            "name",
            "date",
            "origin",
            "destination",
            "one_way_km",
            "round_trip",
            "occurrences",
            "notes",
            "vehicles",
            "selected_vehicle_id",
        ]

    def validate_vehicles(self, value):
        if not value:
            raise serializers.ValidationError("Debes seleccionar al menos un vehículo.")
        return value


class TripMetadataUpdateSerializer(serializers.ModelSerializer):
    """Editing a trip only touches descriptive fields (section 61). Distance,
    round-trip/occurrences and the compared vehicles are frozen inputs to a
    calculation — changing them means recalculating, which is what
    `duplicate` is for, not a plain field edit."""

    class Meta:
        model = Trip
        fields = ["name", "date", "origin", "destination", "notes"]


class TripDuplicateSerializer(serializers.Serializer):
    name = serializers.CharField(required=False, allow_blank=True, default=None)
    date = serializers.DateField(required=False, default=None)
    origin = serializers.CharField(required=False, allow_blank=True, default=None)
    destination = serializers.CharField(required=False, allow_blank=True, default=None)
    one_way_km = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, default=None
    )
    round_trip = serializers.BooleanField(required=False, default=None, allow_null=True)
    occurrences = serializers.IntegerField(required=False, default=None)
    notes = serializers.CharField(required=False, allow_blank=True, default=None)
    selected_vehicle_id = serializers.IntegerField(required=False, allow_null=True, default=None)
