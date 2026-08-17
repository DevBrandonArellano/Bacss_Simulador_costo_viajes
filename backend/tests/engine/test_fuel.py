from decimal import Decimal

import pytest

from engine.fuel import calculate_fuel_cost, calculate_fuel_required
from engine.types import ConsumptionRate, ConsumptionUnit


def test_basic_fuel_required():
    # section 16: 200km / 10km/L = 20L
    rate = ConsumptionRate(Decimal("10"), ConsumptionUnit.KM_PER_LITER)
    result = calculate_fuel_required(Decimal("200"), rate)
    assert result == Decimal("20")


def test_basic_fuel_cost():
    # section 16: 20L * $2.80 = $56
    cost = calculate_fuel_cost(Decimal("20"), Decimal("2.80"))
    assert cost == Decimal("56.00")


def test_zero_distance_yields_zero_fuel():
    rate = ConsumptionRate(Decimal("10"), ConsumptionUnit.KM_PER_LITER)
    assert calculate_fuel_required(Decimal("0"), rate) == Decimal("0")


def test_negative_distance_raises():
    rate = ConsumptionRate(Decimal("10"), ConsumptionUnit.KM_PER_LITER)
    with pytest.raises(ValueError):
        calculate_fuel_required(Decimal("-1"), rate)


def test_zero_consumption_raises():
    rate = ConsumptionRate(Decimal("0"), ConsumptionUnit.KM_PER_LITER)
    with pytest.raises(ValueError):
        calculate_fuel_required(Decimal("200"), rate)


def test_zero_price_yields_zero_cost():
    assert calculate_fuel_cost(Decimal("20"), Decimal("0")) == Decimal("0")


def test_negative_fuel_required_raises():
    with pytest.raises(ValueError):
        calculate_fuel_cost(Decimal("-1"), Decimal("2.80"))


def test_negative_price_raises():
    with pytest.raises(ValueError):
        calculate_fuel_cost(Decimal("20"), Decimal("-1"))


def test_electric_vehicle_fuel_and_cost():
    # section 45: 200km, 18 kWh/100km, $0.10/kWh -> 36 kWh, $3.60
    rate = ConsumptionRate(Decimal("18"), ConsumptionUnit.KWH_PER_100KM)
    fuel = calculate_fuel_required(Decimal("200"), rate)
    assert fuel.quantize(Decimal("0.0001")) == Decimal("36.0000")
    cost = calculate_fuel_cost(fuel, Decimal("0.10"))
    assert cost.quantize(Decimal("0.01")) == Decimal("3.60")
