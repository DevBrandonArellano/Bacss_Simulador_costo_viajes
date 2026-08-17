from decimal import Decimal

import pytest

from engine.conversions import (
    km_per_liter_to_liters_per_100km,
    km_per_liter_to_mpg,
    liters_per_100km_to_km_per_liter,
    mpg_to_km_per_liter,
    to_km_per_unit,
)
from engine.types import ConsumptionRate, ConsumptionUnit


def test_km_per_liter_passthrough():
    rate = ConsumptionRate(Decimal("14"), ConsumptionUnit.KM_PER_LITER)
    assert to_km_per_unit(rate) == Decimal("14")


def test_liters_per_100km_conversion():
    # 7.14 L/100km ~ 14 km/L (section 12)
    rate = ConsumptionRate(Decimal("7.14"), ConsumptionUnit.LITERS_PER_100KM)
    result = to_km_per_unit(rate)
    assert result.quantize(Decimal("0.01")) == Decimal("14.01")


def test_km_per_liter_to_liters_per_100km_roundtrip():
    original = Decimal("14")
    converted = km_per_liter_to_liters_per_100km(original)
    back = liters_per_100km_to_km_per_liter(converted)
    assert back == original


def test_kwh_per_100km_conversion():
    # section 45: 18 kWh/100km -> ~5.5556 km/kWh
    rate = ConsumptionRate(Decimal("18"), ConsumptionUnit.KWH_PER_100KM)
    result = to_km_per_unit(rate)
    assert result.quantize(Decimal("0.0001")) == Decimal("5.5556")


def test_km_per_kwh_passthrough():
    rate = ConsumptionRate(Decimal("5"), ConsumptionUnit.KM_PER_KWH)
    assert to_km_per_unit(rate) == Decimal("5")


def test_mpg_roundtrip():
    original = Decimal("30")
    km_per_l = mpg_to_km_per_liter(original)
    back = km_per_liter_to_mpg(km_per_l)
    assert back.quantize(Decimal("0.0001")) == original.quantize(Decimal("0.0001"))


@pytest.mark.parametrize(
    "value,unit",
    [
        (Decimal("0"), ConsumptionUnit.KM_PER_LITER),
        (Decimal("-1"), ConsumptionUnit.KM_PER_LITER),
        (Decimal("0"), ConsumptionUnit.LITERS_PER_100KM),
        (Decimal("-5"), ConsumptionUnit.MPG),
    ],
)
def test_non_positive_consumption_raises(value, unit):
    with pytest.raises(ValueError):
        to_km_per_unit(ConsumptionRate(value, unit))


@pytest.mark.parametrize("fn,value", [
    (km_per_liter_to_liters_per_100km, Decimal("0")),
    (liters_per_100km_to_km_per_liter, Decimal("0")),
    (mpg_to_km_per_liter, Decimal("0")),
    (km_per_liter_to_mpg, Decimal("-1")),
])
def test_non_positive_direct_conversions_raise(fn, value):
    with pytest.raises(ValueError):
        fn(value)
