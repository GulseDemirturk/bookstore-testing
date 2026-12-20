"""INTENTIONALLY FLAKY (order-dependent) - demonstration only, not part of the suite.

Cause: all tests share ONE module-level Bookstore. Whether a test passes
depends on which tests ran before it and changed the shared stock/orders.
"""
from bookstore.orders import Bookstore

SHARED_SHOP = Bookstore({'A': 3})


def test_place_order():
    SHARED_SHOP.place('O1', 'A', 2, 1000)
    assert SHARED_SHOP.stock['A'] == 1


def test_initial_stock_is_three():
    assert SHARED_SHOP.stock['A'] == 3


def test_cancel_restores_stock():
    SHARED_SHOP.place('O2', 'A', 1, 1000)
    SHARED_SHOP.cancel('O2')
    assert SHARED_SHOP.stock['A'] == 3
