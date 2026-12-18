from decimal import Decimal

import pytest

from engine.types import ConsumptionRate, ConsumptionUnit
from engine.usage_profile import blend_consumption

KM_PER_LITER = ConsumptionUnit.KM_PER_LITER
LITERS_PER_100KM = ConsumptionUnit.LITERS_PER_100KM
KM_PER_KWH = ConsumptionUnit.KM_PER_KWH
KWH_PER_100KM = ConsumptionUnit.KWH_PER_100KM

URBAN_10 = ConsumptionRate(Decimal("10"), KM_PER_LITER)
HIGHWAY_16 = ConsumptionRate(Decimal("16"), KM_PER_LITER)


def test_blend_30_percent_city():
    result = blend_consumption(30, URBAN_10, HIGHWAY_16)
    assert result == ConsumptionRate(Decimal("13.5593"), KM_PER_LITER)


def test_blend_normalizes_mixed_units():
    # 6.25 L/100km == 16 km/L
    result = blend_consumption(30, URBAN_10, ConsumptionRate(Decimal("6.25"), LITERS_PER_100KM))
    assert result.value == Decimal("13.5593")
    assert result.unit == KM_PER_LITER


def test_blend_zero_and_hundred_percent():
    assert blend_consumption(0, URBAN_10, HIGHWAY_16).value == Decimal("16.0000")
    assert blend_consumption(100, URBAN_10, HIGHWAY_16).value == Decimal("10.0000")


def test_blend_electric_returns_km_per_kwh():
    result = blend_consumption(
        50,
        ConsumptionRate(Decimal("8"), KM_PER_KWH),
        ConsumptionRate(Decimal("20"), KWH_PER_100KM),
    )
    assert result == ConsumptionRate(Decimal("6.1538"), KM_PER_KWH)


@pytest.mark.parametrize("share", [-1, 101])
def test_blend_rejects_out_of_range(share):
    with pytest.raises(ValueError):
        blend_consumption(share, URBAN_10, HIGHWAY_16)


def test_blend_rejects_mixing_electric_and_liquid():
    with pytest.raises(ValueError):
        blend_consumption(50, URBAN_10, ConsumptionRate(Decimal("20"), KWH_PER_100KM))
