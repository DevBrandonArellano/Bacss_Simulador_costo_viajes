from rest_framework import serializers

from .models import DepreciationRecord, Insurance, Tax


class InsuranceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Insurance
        fields = [
            "id",
            "vehicle",
            "company",
            "premium",
            "periodicity",
            "start_date",
            "end_date",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "vehicle", "created_at"]


class TaxSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tax
        fields = [
            "id",
            "vehicle",
            "name",
            "amount",
            "periodicity",
            "paid_date",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "vehicle", "created_at"]


class DepreciationRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepreciationRecord
        fields = ["id", "vehicle", "date", "estimated_value", "notes", "created_at"]
        read_only_fields = ["id", "vehicle", "created_at"]


class TcoRequestSerializer(serializers.Serializer):
    annual_km = serializers.DecimalField(max_digits=10, decimal_places=2)
