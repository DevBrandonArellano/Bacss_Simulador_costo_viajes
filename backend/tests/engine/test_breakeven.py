from decimal import Decimal

import pytest

from engine.breakeven import calculate_break_even


def test_break_even_section_55():
    # Vehicle A $20,000 vs Vehicle B $25,000 (diff $5,000).
    # B is more efficient: cost/km A=0.20, cost/km B=0.16 -> savings 0.04/km
    # -> breakeven at 5000 / 0.04 = 125,000 km (matches spec example).
    result = calculate_break_even(
        price_difference=Decimal("5000"),
        cost_per_km_a=Decimal("0.20"),
        cost_per_km_b=Decimal("0.16"),
    )
    assert result.savings_per_km == Decimal("0.04")
    assert result.breakeven_km == Decimal("125000")


def test_break_even_no_savings_never_breaks_even():
    result = calculate_break_even(
        price_difference=Decimal("5000"),
        cost_per_km_a=Decimal("0.16"),
        cost_per_km_b=Decimal("0.16"),
    )
    assert result.breakeven_km is None


def test_break_even_negative_savings_never_breaks_even():
    result = calculate_break_even(
        price_difference=Decimal("5000"),
        cost_per_km_a=Decimal("0.10"),
        cost_per_km_b=Decimal("0.16"),
    )
    assert result.breakeven_km is None


def test_break_even_negative_price_difference_raises():
    with pytest.raises(ValueError):
        calculate_break_even(Decimal("-1"), Decimal("0.20"), Decimal("0.16"))


def test_break_even_negative_cost_per_km_raises():
    with pytest.raises(ValueError):
        calculate_break_even(Decimal("5000"), Decimal("-0.1"), Decimal("0.16"))
