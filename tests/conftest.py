import time

import pytest


@pytest.fixture(autouse=True)
def london_time(monkeypatch):
    monkeypatch.setenv("TZ", "Europe/London")
    time.tzset()


@pytest.fixture(autouse=True)
def config_home(monkeypatch, tmp_path):
    """Keep tests away from the real ~/.config."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    return tmp_path
