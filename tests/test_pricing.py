"""Pricing tests derived from equivalence partitions, BVA and decision tables.

Requirement IDs (see report, section "Traceability"):
  REQ-P1  Negative subtotal -> ValueError; zero is valid.
  REQ-P2  Discount: premium 15% if subtotal >= 10,000 else 10%;
          non-premium 5% with coupon else 0%; no stacking.
  REQ-P3  Shipping: free if subtotal >= 15,000; else premium 500,
          non-premium express 1,500, otherwise 1,000.
  REQ-P4  Total = subtotal - floor(discount) + shipping; shipping uses the
          original subtotal.
"""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# ---------------------------------------------------------------- REQ-P1
@pytest.mark.parametrize('func, args', [
    (discount_rate, (False, False)),
    (shipping_fee, (False, False)),
    (order_total, (False, False, False)),
])
@pytest.mark.parametrize('subtotal', [-1, -10000])
def test_p1_negative_subtotal_raises(func, args, subtotal):
    """REQ-P1, EP invalid partition (subtotal < 0), BVA value -1."""
    with pytest.raises(ValueError):
        func(subtotal, *args)


def test_p1_zero_subtotal_is_valid():
    """REQ-P1, BVA lower valid boundary 0."""
    assert discount_rate(0, True, True) == 10
    assert discount_rate(0, False, False) == 0
    assert shipping_fee(0, False, False) == 1000
    assert order_total(0, False, False, False) == 1000


# ---------------------------------------------------------------- REQ-P2
# Complete decision table for discount: C1 subtotal >= 10,000, C2 premium, C3 coupon.
DISCOUNT_COMPLETE_TABLE = [
    # rule, subtotal, premium, coupon, expected %
    ('D1', 10000, True, True, 15),
    ('D2', 10000, True, False, 15),
    ('D3', 10000, False, True, 5),
    ('D4', 10000, False, False, 0),
    ('D5', 9999, True, True, 10),
    ('D6', 9999, True, False, 10),
    ('D7', 9999, False, True, 5),
    ('D8', 9999, False, False, 0),
]


@pytest.mark.parametrize('rule, subtotal, premium, coupon, expected',
                         DISCOUNT_COMPLETE_TABLE,
                         ids=[r[0] for r in DISCOUNT_COMPLETE_TABLE])
def test_p2_discount_decision_table(rule, subtotal, premium, coupon, expected):
    """REQ-P2, every rule of the complete discount decision table."""
    assert discount_rate(subtotal, premium, coupon) == expected


@pytest.mark.parametrize('subtotal, expected', [
    (1, 10), (9999, 10), (10000, 15), (10001, 15), (50000, 15),
])
def test_p2_premium_threshold_boundaries(subtotal, expected):
    """REQ-P2, BVA around 10,000 for premium customers."""
    assert discount_rate(subtotal, True, False) == expected


@pytest.mark.parametrize('subtotal', [0, 9999, 10000, 20000])
def test_p2_premium_and_coupon_do_not_stack(subtotal):
    """REQ-P2, a coupon adds nothing for premium customers."""
    assert discount_rate(subtotal, True, True) == discount_rate(subtotal, True, False)


@pytest.mark.parametrize('subtotal', [0, 9999, 10000, 20000])
def test_p2_non_premium_threshold_irrelevant(subtotal):
    """REQ-P2, reduced-table don't-care: threshold irrelevant for non-premium."""
    assert discount_rate(subtotal, False, True) == 5
    assert discount_rate(subtotal, False, False) == 0


# ---------------------------------------------------------------- REQ-P3
# Complete decision table for shipping: C1 subtotal >= 15,000, C2 premium, C3 express.
SHIPPING_COMPLETE_TABLE = [
    ('S1', 15000, True, True, 0),
    ('S2', 15000, True, False, 0),
    ('S3', 15000, False, True, 0),
    ('S4', 15000, False, False, 0),
    ('S5', 14999, True, True, 500),
    ('S6', 14999, True, False, 500),
    ('S7', 14999, False, True, 1500),
    ('S8', 14999, False, False, 1000),
]


@pytest.mark.parametrize('rule, subtotal, premium, express, expected',
                         SHIPPING_COMPLETE_TABLE,
                         ids=[r[0] for r in SHIPPING_COMPLETE_TABLE])
def test_p3_shipping_decision_table(rule, subtotal, premium, express, expected):
    """REQ-P3, every rule of the complete shipping decision table."""
    assert shipping_fee(subtotal, premium, express) == expected


@pytest.mark.parametrize('subtotal, expected', [
    (0, 1000), (14999, 1000), (15000, 0), (15001, 0),
])
def test_p3_free_shipping_boundaries(subtotal, expected):
    """REQ-P3, BVA around 15,000 for standard shipping."""
    assert shipping_fee(subtotal, False, False) == expected


# ---------------------------------------------------------------- REQ-P4
@pytest.mark.parametrize('subtotal, premium, coupon, express, expected', [
    (5000, False, False, False, 6000),     # no discount, standard shipping
    (5000, False, True, True, 6250),       # 5000 - 250 + 1500
    (9999, True, False, False, 9500),      # 9999 - 999 (999.9 floored) + 500
    (10000, True, False, False, 9000),     # 10000 - 1500 + 500 (threshold)
    (101, False, True, False, 1096),       # 101 - 5 (5.05 floored) + 1000
    (14999, False, True, False, 15250),    # 14999 - 749 (749.95 floored) + 1000
    (15000, True, False, True, 12750),     # shipping on ORIGINAL subtotal: free
    (15789, False, True, False, 15000),    # 15789 - 789 (789.45 floored) + 0
])
def test_p4_order_total(subtotal, premium, coupon, express, expected):
    """REQ-P4 (with REQ-P2/P3), totals incl. floor rounding of the discount."""
    assert order_total(subtotal, premium, coupon, express) == expected


def test_p4_shipping_uses_original_subtotal_not_discounted():
    """REQ-P4: 15,000 with 15% discount is 12,750 after discount, still free."""
    total = order_total(15000, True, True, False)
    assert total == 15000 - 2250 + 0
