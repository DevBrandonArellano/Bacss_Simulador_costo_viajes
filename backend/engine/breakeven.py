"""Purchase break-even calculation (section 55).

Given the extra purchase price of a more expensive-but-more-efficient
vehicle B over a cheaper vehicle A, and the running cost/km of each,
compute how many kilometers must be driven to recover the price
difference through fuel savings.
"""
from decimal import Decimal

from .types import BreakEvenResult


def calculate_break_even(
    price_difference: Decimal,
    cost_per_km_a: Decimal,
    cost_per_km_b: Decimal,
) -> BreakEvenResult:
    if price_difference < 0:
        raise ValueError("price_difference cannot be negative")
    if cost_per_km_a < 0 or cost_per_km_b < 0:
        raise ValueError("cost_per_km values cannot be negative")

    savings_per_km = cost_per_km_a - cost_per_km_b
    breakeven_km = price_difference / savings_per_km if savings_per_km > 0 else None

    return BreakEvenResult(
        price_difference=price_difference,
        cost_per_km_a=cost_per_km_a,
        cost_per_km_b=cost_per_km_b,
        savings_per_km=savings_per_km,
        breakeven_km=breakeven_km,
    )
