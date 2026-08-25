from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .serializers import (
    BreakEvenRequestSerializer,
    ProjectionRequestSerializer,
    ScenarioRequestSerializer,
)


class DashboardView(APIView):
    def get(self, request):
        today = timezone.localdate()
        year = int(request.query_params.get("year", today.year))
        month = int(request.query_params.get("month", today.month))
        return Response(services.dashboard_summary(request.user, year, month))


class MonthlyHistoryView(APIView):
    def get(self, request):
        months = int(request.query_params.get("months", 6))
        months = max(1, min(months, 24))
        return Response(services.monthly_history(request.user, months))


class CostByVehicleView(APIView):
    def get(self, request):
        return Response(services.cost_by_vehicle(request.user))


class ProjectionView(APIView):
    def post(self, request):
        serializer = ProjectionRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(services.vehicle_projection(request.user, serializer.validated_data))


class BreakEvenView(APIView):
    def post(self, request):
        serializer = BreakEvenRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = services.vehicle_break_even(
            request.user, data["vehicle_a"], data["vehicle_b"], data["price_difference"]
        )
        return Response(result)


class ScenarioView(APIView):
    def post(self, request):
        serializer = ScenarioRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(services.vehicle_scenario_range(request.user, serializer.validated_data))
