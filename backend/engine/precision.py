"""Centralized rounding/precision rules for the calculation engine.

Internal arithmetic is kept at full Decimal precision; values are only
quantized at the boundary where a result is about to be persisted or
displayed (section 76 of the spec).
"""
from decimal import Decimal, ROUND_HALF_UP

MONEY_QUANTIZE = Decimal("0.01")
COST_PER_KM_QUANTIZE = Decimal("0.001")
FUEL_QUANTIZE = Decimal("0.0001")
CONSUMPTION_QUANTIZE = Decimal("0.0001")


def quantize_money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANTIZE, rounding=ROUND_HALF_UP)


def quantize_cost_per_km(value: Decimal) -> Decimal:
    return value.quantize(COST_PER_KM_QUANTIZE, rounding=ROUND_HALF_UP)


def quantize_fuel(value: Decimal) -> Decimal:
    return value.quantize(FUEL_QUANTIZE, rounding=ROUND_HALF_UP)


def quantize_consumption(value: Decimal) -> Decimal:
    return value.quantize(CONSUMPTION_QUANTIZE, rounding=ROUND_HALF_UP)
