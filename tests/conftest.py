"""Shared fixtures. Every fixture builds a fresh object, so tests stay independent."""
import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """A fresh store: SKU 'A' has 5 copies, 'B' has 1, 'Z' is out of stock."""
    return Bookstore({'A': 5, 'B': 1, 'Z': 0})


@pytest.fixture
def snapshot():
    """Return a deep copy of a store's stock and orders, to prove nothing changed."""
    def take(store):
        return copy.deepcopy(store.stock), copy.deepcopy(store.orders)
    return take
