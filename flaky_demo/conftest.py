"""Shuffle test order inside this demo folder only.

FLAKY_SEED controls the order so every run is reproducible. Real projects get
the same effect from pytest-randomly or pytest-xdist, which change test order
or distribution between runs.
"""
import os
import random


def pytest_collection_modifyitems(items):
    seed = os.environ.get('FLAKY_SEED')
    if seed is not None:
        random.Random(int(seed)).shuffle(items)
