import time

import pytest


@pytest.fixture(autouse=True)
def london_time(monkeypatch):
    monkeypatch.setenv("TZ", "Europe/London")
    time.tzset()
