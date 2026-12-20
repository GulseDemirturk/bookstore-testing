"""Inventory and order-lifecycle tests (EP, BVA and state-transition table).

Requirement IDs:
  REQ-O1  Valid order needs unique ID, existing SKU, quantity > 0,
          unit price > 0 and sufficient stock (exact stock allowed).
          Invalid orders raise ValueError and change nothing.
  REQ-O2  Successful order: stock -= quantity, total stored, status PLACED.
  REQ-O3  Only PLACED orders can be shipped/cancelled. Ship -> SHIPPED, stock
          unchanged. Cancel -> CANCELLED, stock restored exactly once.
  REQ-O4  SHIPPED/CANCELLED are terminal; invalid transitions raise ValueError
          and change nothing. Unknown order ID -> KeyError.
"""
import pytest

from bookstore.orders import Bookstore
from bookstore.pricing import order_total


# ---------------------------------------------------------------- REQ-O2
def test_o2_successful_order_effects(shop):
    total = shop.place('O1', 'A', 2, 2000)
    assert total == 5000                       # 4000 - 0 + 1000
    assert shop.stock['A'] == 3
    assert shop.orders['O1'] == {'sku': 'A', 'quantity': 2,
                                 'total': 5000, 'status': 'PLACED'}


def test_o2_stored_total_uses_pricing_rules(shop):
    """2 x 5,000 = 10,000 premium -> 15% discount, 500 shipping."""
    total = shop.place('O1', 'A', 2, 5000, premium=True)
    assert total == order_total(10000, True, False, False) == 9000
    assert shop.orders['O1']['total'] == 9000


def test_o2_flags_are_passed_to_pricing(shop):
    total = shop.place('O1', 'A', 1, 3000, coupon=True, express=True)
    assert total == 3000 - 150 + 1500


def test_o2_other_skus_unchanged(shop):
    shop.place('O1', 'A', 1, 100)
    assert shop.stock == {'A': 4, 'B': 1, 'Z': 0}


def test_o2_initial_stock_is_copied():
    initial = {'A': 3}
    store = Bookstore(initial)
    store.place('O1', 'A', 1, 100)
    assert initial == {'A': 3}


# ---------------------------------------------------------------- REQ-O1 (valid boundaries)
@pytest.mark.parametrize('quantity', [1, 4, 5])
def test_o1_valid_quantity_boundaries(shop, quantity):
    """BVA: 1 (min), stock-1, stock (exact stock is permitted)."""
    shop.place('O1', 'A', quantity, 100)
    assert shop.stock['A'] == 5 - quantity
    assert shop.orders['O1']['status'] == 'PLACED'


def test_o1_exact_stock_of_single_item(shop):
    shop.place('O1', 'B', 1, 100)
    assert shop.stock['B'] == 0


def test_o1_minimum_unit_price(shop):
    assert shop.place('O1', 'A', 1, 1) == 1 + 1000


# ---------------------------------------------------------------- REQ-O1 (invalid partitions)
@pytest.mark.parametrize('sku, quantity, unit_price', [
    ('X', 1, 100),       # unknown SKU
    ('A', 0, 100),       # quantity boundary 0
    ('A', -1, 100),      # negative quantity
    ('A', 1, 0),         # unit price boundary 0
    ('A', 1, -1),        # negative unit price
    ('A', 6, 100),       # stock + 1
    ('A', 100, 100),     # far above stock
    ('Z', 1, 100),       # out-of-stock SKU
])
def test_o1_invalid_order_raises_and_changes_nothing(shop, snapshot, sku, quantity, unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', sku, quantity, unit_price)
    assert snapshot(shop) == before


def test_o1_duplicate_order_id_raises_and_changes_nothing(shop, snapshot):
    shop.place('O1', 'A', 1, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'B', 1, 100)
    assert snapshot(shop) == before


def test_o1_order_id_stays_used_after_cancel(shop, snapshot):
    shop.place('O1', 'A', 1, 100)
    shop.cancel('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 1, 100)
    assert snapshot(shop) == before


def test_o1_stock_exhausted_by_earlier_orders(shop, snapshot):
    shop.place('O1', 'A', 3, 100)
    shop.place('O2', 'A', 2, 100)          # takes exactly the remaining 2
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O3', 'A', 1, 100)
    assert snapshot(shop) == before


# ---------------------------------------------------------------- REQ-O3 valid transitions
def test_o3_ship_placed_order(shop):
    shop.place('O1', 'A', 2, 100)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_o3_cancel_placed_order_restores_stock(shop):
    shop.place('O1', 'A', 2, 100)
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5


def test_o3_cancel_restores_only_its_own_quantity(shop):
    shop.place('O1', 'A', 2, 100)
    shop.place('O2', 'A', 1, 100)
    shop.cancel('O1')
    assert shop.stock['A'] == 4
    assert shop.orders['O2']['status'] == 'PLACED'


# ---------------------------------------------------------------- REQ-O4 invalid transitions
@pytest.mark.parametrize('first, second', [
    ('ship', 'ship'),
    ('ship', 'cancel'),
    ('cancel', 'ship'),
    ('cancel', 'cancel'),
])
def test_o4_terminal_states_reject_transitions(shop, snapshot, first, second):
    shop.place('O1', 'A', 2, 100)
    getattr(shop, first)('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)('O1')
    assert snapshot(shop) == before


def test_o4_cancel_twice_restores_stock_once(shop):
    shop.place('O1', 'A', 2, 100)
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.stock['A'] == 5


@pytest.mark.parametrize('action', ['ship', 'cancel'])
def test_o4_unknown_order_raises_key_error(shop, snapshot, action):
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, action)('NOPE')
    assert snapshot(shop) == before
