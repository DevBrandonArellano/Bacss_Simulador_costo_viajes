from rest_framework import serializers

from apps.trips.serializers import TripVehicleInputSerializer


class ProjectionRequestSerializer(TripVehicleInputSerializer):
    """Vehicle + consumption spec (inherited) plus how much the vehicle
    is driven (section 25-27): either a flat monthly distance, or a
    recurring route + frequency the app turns into one."""

    distance_km_per_month = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, allow_null=True, default=None
    )
    one_way_km = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, allow_null=True, default=None
    )
    round_trip = serializers.BooleanField(required=False, default=False)
    occurrences_per_month = serializers.IntegerField(required=False, allow_null=True, default=None)

    def validate(self, attrs):
        has_flat = attrs.get("distance_km_per_month") is not None
        has_frequency = attrs.get("one_way_km") is not None and attrs.get("occurrences_per_month") is not None
        if has_flat == has_frequency:
            raise serializers.ValidationError(
                "Envía distance_km_per_month, o one_way_km + occurrences_per_month, pero no ambos."
            )
        return attrs


class ScenarioRequestSerializer(ProjectionRequestSerializer):
    """Same vehicle + distance inputs as ProjectionRequestSerializer plus an
    optional explicit maintenance cost/km override (section 57-58). When
    omitted, the vehicle's own computed real cost/km is used (section 36) —
    falling back to 0 if the vehicle has no maintenance history yet."""

    maintenance_cost_per_km = serializers.DecimalField(
        max_digits=10, decimal_places=4, required=False, allow_null=True, default=None
    )


class BreakEvenRequestSerializer(serializers.Serializer):
    vehicle_a = TripVehicleInputSerializer()
    vehicle_b = TripVehicleInputSerializer()
    price_difference = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        allow_null=True,
        default=None,
        help_text=(
            "Diferencia de precio de compra (B - A). Si se omite, se calcula "
            "desde purchase_price de ambos vehículos."
        ),
    )
