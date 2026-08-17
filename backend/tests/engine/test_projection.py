from decimal import Decimal

from engine.projection import (
    calculate_annual_projection,
    calculate_monthly_projection,
    calculate_projection_from_frequency,
)
from engine.types import ConsumptionRate, ConsumptionUnit


def test_monthly_projection_section_25():
    # 2000 km/month, 14 km/L (vehicle A) -> 142.857... L
    rate = ConsumptionRate(Decimal("14"), ConsumptionUnit.KM_PER_LITER)
    result = calculate_monthly_projection(Decimal("2000"), rate, Decimal("2.80"))
    assert result.fuel_required.quantize(Decimal("0.01")) == Decimal("142.86")


def test_monthly_projection_vehicle_b_section_25():
    # 2000 km/month, 11 km/L (vehicle B) -> 181.818... L
    rate = ConsumptionRate(Decimal("11"), ConsumptionUnit.KM_PER_LITER)
    result = calculate_monthly_projection(Decimal("2000"), rate, Decimal("2.80"))
    assert result.fuel_required.quantize(Decimal("0.01")) == Decimal("181.82")


def test_annual_projection_section_26():
    # 2000 km/month -> 24000 km/year
    rate = ConsumptionRate(Decimal("10"), ConsumptionUnit.KM_PER_LITER)
    result = calculate_annual_projection(Decimal("2000"), rate, Decimal("2.80"))
    assert result.distance_km == Decimal("24000")


def test_projection_from_frequency_section_27():
    # Casa -> Trabajo, 30km ida y vuelta = 15km one-way round trip, 22 times/month
    rate = ConsumptionRate(Decimal("14"), ConsumptionUnit.KM_PER_LITER)
    result = calculate_projection_from_frequency(
        one_way_km=Decimal("15"),
        round_trip=True,
        occurrences_per_month=22,
        consumption=rate,
        price_per_unit=Decimal("2.80"),
    )
    assert result.distance_km == Decimal("660")

    annual = result.distance_km * Decimal(12)
    assert annual == Decimal("7920")
