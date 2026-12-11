"""Розрахунок вартості замовлення.

Публічний контракт модуля — функція `calculate_order_total`, поведінку якої
фіксують тести курсу в `tests/legacy/test_pricing.py`.
"""

from collections.abc import Iterable, Mapping
from typing import NamedTuple


class _DiscountTier(NamedTuple):
    min_total: float
    rate: float


BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_ORDER_THRESHOLD = 1000
MEDIUM_ORDER_THRESHOLD = 500

CUSTOMER_DISCOUNT_TIERS: dict[str, tuple[_DiscountTier, ...]] = {
    "regular": (
        _DiscountTier(min_total=HIGH_ORDER_THRESHOLD, rate=0.1),
        _DiscountTier(min_total=MEDIUM_ORDER_THRESHOLD, rate=0.05),
    ),
    "vip": (
        _DiscountTier(min_total=HIGH_ORDER_THRESHOLD, rate=0.15),
        _DiscountTier(min_total=MEDIUM_ORDER_THRESHOLD, rate=0.1),
    ),
    "staff": (
        _DiscountTier(min_total=HIGH_ORDER_THRESHOLD, rate=0.2),
        _DiscountTier(min_total=MEDIUM_ORDER_THRESHOLD, rate=0.15),
    ),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05

SPRING_PROMO_CODE = "SPRING"
SPRING_PROMO_MIN_TOTAL = 300
SPRING_PROMO_DISCOUNT = 50

REGION_LOCAL = "local"
REGION_NATIONAL = "national"

DELIVERY_DISCOUNT_THRESHOLD = 800
FREE_DELIVERY_FEE = 0
NATIONAL_BASE_DELIVERY_FEE = 60
INTERNATIONAL_HIGH_ORDER_DELIVERY_FEE = 100
INTERNATIONAL_BASE_DELIVERY_FEE = 150

PRICE_PRECISION = 2


def _apply_percentage_discount(amount: float, rate: float) -> float:
    return amount - amount * rate


def _calculate_line_total(item: Mapping[str, float]) -> float:
    quantity = item["quantity"]
    price = item["price"]
    if quantity <= 0 or price <= 0:
        return 0
    line = price * quantity
    if quantity >= BULK_QUANTITY_THRESHOLD:
        return _apply_percentage_discount(line, BULK_DISCOUNT_RATE)
    return line


def _calculate_items_subtotal(items: Iterable[Mapping[str, float]]) -> float:
    return sum(_calculate_line_total(item) for item in items)


def _apply_customer_discount(total: float, customer_type: str) -> float:
    for tier in CUSTOMER_DISCOUNT_TIERS.get(customer_type, ()):
        if total > tier.min_total:
            return _apply_percentage_discount(total, tier.rate)
    return total


def _apply_promo_discount(total: float, promo_code: str | None) -> float:
    if promo_code == WELCOME_PROMO_CODE:
        return _apply_percentage_discount(total, WELCOME_DISCOUNT_RATE)
    if promo_code == SPRING_PROMO_CODE and total > SPRING_PROMO_MIN_TOTAL:
        return total - SPRING_PROMO_DISCOUNT
    return total


def _calculate_delivery_fee(total: float, region: str) -> float:
    if region == REGION_LOCAL:
        return FREE_DELIVERY_FEE
    if region == REGION_NATIONAL:
        return (
            FREE_DELIVERY_FEE if total > DELIVERY_DISCOUNT_THRESHOLD else NATIONAL_BASE_DELIVERY_FEE
        )
    return (
        INTERNATIONAL_HIGH_ORDER_DELIVERY_FEE
        if total > DELIVERY_DISCOUNT_THRESHOLD
        else INTERNATIONAL_BASE_DELIVERY_FEE
    )


def calculate_order_total(
    items: Iterable[Mapping[str, float]],
    customer_type: str,
    promo_code: str | None,
    region: str,
) -> float:
    """Повертає підсумкову вартість замовлення з урахуванням знижок і доставки."""
    total = _calculate_items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_discount(total, promo_code)
    total += _calculate_delivery_fee(total, region)
    return round(max(total, 0), PRICE_PRECISION)
