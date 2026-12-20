"""Experiment: a suite written ONLY to reach 100% statement and branch coverage,
using one mid-partition value per branch and no boundary values.
Used to show that full coverage does not imply a high mutation score."""
import pytest

from bookstore.orders import Bookstore
from bookstore.pricing import discount_rate, order_total, shipping_fee


def test_discount_branches():
    with pytest.raises(ValueError):
        discount_rate(-500, False, False)
    assert discount_rate(20000, True, False) == 15
    assert discount_rate(5000, True, False) == 10
    assert discount_rate(5000, False, True) == 5
    assert discount_rate(5000, False, False) == 0


def test_shipping_branches():
    with pytest.raises(ValueError):
        shipping_fee(-500, False, False)
    assert shipping_fee(20000, False, False) == 0
    assert shipping_fee(5000, True, False) == 500
    assert shipping_fee(5000, False, True) == 1500
    assert shipping_fee(5000, False, False) == 1000


def test_total():
    assert order_total(5000, False, False, False) == 6000


def test_orders_branches():
    shop = Bookstore({'A': 10})
    with pytest.raises(ValueError):
        shop.place('X', 'missing', 1, 100)
    with pytest.raises(ValueError):
        shop.place('X', 'A', 50, 100)
    shop.place('O1', 'A', 2, 100)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 2, 100)
    shop.ship('O1')
    with pytest.raises(ValueError):
        shop.ship('O1')
    shop.place('O2', 'A', 3, 100)
    shop.cancel('O2')
    with pytest.raises(ValueError):
        shop.cancel('O2')
    assert shop.stock['A'] == 8
