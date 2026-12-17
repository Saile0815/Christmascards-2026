"""Timestamped serial logger"""

import time

ENABLED = True
CATEGORIES = None  # e.g. {"BUTTON", "STATE", "SETTING"}, or None for all

_START_TIME = time.monotonic()


def log(category, message):
    if not ENABLED:
        return
    if CATEGORIES is not None and category not in CATEGORIES:
        return
    print("[{:8.3f}s] [{:<7}] {}".format(time.monotonic() - _START_TIME, category, message))
