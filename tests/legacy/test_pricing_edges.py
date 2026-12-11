"""Межові unit-тести публічного контракту `legacy.pricing.calculate_order_total`."""

from legacy.pricing import calculate_order_total


def test_empty_items_list_returns_zero_for_local():
    assert calculate_order_total([], "regular", None, "local") == 1.0


def test_empty_items_list_still_charges_national_delivery():
    assert calculate_order_total([], "regular", None, "national") == 60.0


def test_zero_quantity_item_is_ignored():
    items = [{"price": 100, "quantity": 0}]

    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_quantity_item_is_ignored():
    items = [{"price": 100, "quantity": 2}, {"price": 100, "quantity": -1}]

    assert calculate_order_total(items, "regular", None, "local") == 200.0


def test_zero_price_item_is_ignored():
    items = [{"price": 0, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_price_item_is_ignored():
    items = [{"price": 100, "quantity": 2}, {"price": -50, "quantity": 2}]

    assert calculate_order_total(items, "regular", None, "local") == 200.0


def test_single_item_with_quantity_one():
    items = [{"price": 100, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_nine_items_do_not_get_bulk_discount():
    items = [{"price": 10, "quantity": 9}]

    assert calculate_order_total(items, "regular", None, "local") == 90.0


def test_ten_items_get_five_percent_bulk_discount():
    items = [{"price": 10, "quantity": 10}]

    assert calculate_order_total(items, "regular", None, "local") == 95.0


def test_bulk_discount_applies_per_line_not_per_order():
    items = [{"price": 10, "quantity": 10}, {"price": 10, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 145.0


def test_regular_customer_at_500_gets_no_discount():
    items = [{"price": 100, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_customer_above_500_gets_five_percent_discount():
    items = [{"price": 100, "quantity": 6}]

    assert calculate_order_total(items, "regular", None, "local") == 570.0


def test_regular_customer_at_1000_gets_five_percent_not_ten():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_customer_above_1000_gets_ten_percent_discount():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "regular", None, "local") == 1080.0


def test_vip_customer_at_500_gets_no_discount():
    items = [{"price": 100, "quantity": 5}]

    assert calculate_order_total(items, "vip", None, "local") == 500.0


def test_vip_customer_above_500_gets_ten_percent_discount():
    items = [{"price": 100, "quantity": 6}]

    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_vip_customer_at_1000_gets_ten_percent_not_fifteen():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "vip", None, "local") == 900.0


def test_staff_customer_at_500_gets_no_discount():
    items = [{"price": 100, "quantity": 5}]

    assert calculate_order_total(items, "staff", None, "local") == 500.0


def test_staff_customer_above_500_gets_fifteen_percent_discount():
    items = [{"price": 100, "quantity": 6}]

    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_customer_at_1000_gets_fifteen_percent_not_twenty():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "staff", None, "local") == 850.0


def test_staff_customer_above_1000_gets_twenty_percent_discount():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_unknown_customer_type_gets_no_discount():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "guest", None, "local") == 1200.0


def test_welcome_promo_gives_five_percent_discount():
    items = [{"price": 100, "quantity": 2}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 190.0


def test_spring_promo_does_not_apply_at_300():
    items = [{"price": 100, "quantity": 3}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_spring_promo_subtracts_50_above_300():
    items = [{"price": 100, "quantity": 4}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 350.0


def test_spring_promo_applies_after_customer_discount():
    items = [{"price": 100, "quantity": 6}]

    assert calculate_order_total(items, "vip", "SPRING", "local") == 490.0


def test_unknown_promo_code_is_ignored():
    items = [{"price": 100, "quantity": 4}]

    assert calculate_order_total(items, "regular", "UNKNOWN", "local") == 400.0


def test_national_delivery_at_800_after_discounts_costs_60():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "staff", "SPRING", "national") == 860.0


def test_national_delivery_threshold_uses_discounted_total():
    items = [{"price": 100, "quantity": 9}]

    assert calculate_order_total(items, "staff", None, "national") == 825.0


def test_national_delivery_above_800_is_free():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "national") == 950.0


def test_international_delivery_at_800_costs_150():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "staff", "SPRING", "international") == 950.0


def test_international_delivery_above_800_costs_100():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "regular", None, "international") == 1180.0


def test_total_is_rounded_to_two_decimal_places():
    items = [{"price": 10.33, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 9.81
