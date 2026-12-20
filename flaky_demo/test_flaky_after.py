"""Repaired version: each test gets its own fresh Bookstore from a fixture,
so the outcome no longer depends on test order (isolation)."""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 3})


def test_place_order(shop):
    shop.place('O1', 'A', 2, 1000)
    assert shop.stock['A'] == 1


def test_initial_stock_is_three(shop):
    assert shop.stock['A'] == 3


def test_cancel_restores_stock(shop):
    shop.place('O2', 'A', 1, 1000)
    shop.cancel('O2')
    assert shop.stock['A'] == 3
