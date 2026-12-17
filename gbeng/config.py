"""User settings saved between runs, in a small JSON file."""

import json
import os
from pathlib import Path


def config_path() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "gbeng" / "config.json"


def load() -> dict:
    """Return the saved settings. A missing or broken file gives an empty dict."""
    try:
        data = json.loads(config_path().read_text())
    except OSError, ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def save(**settings) -> None:
    """Merge settings into the file. A failed write is ignored: settings are a convenience."""
    path = config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(load() | settings, indent=2) + "\n")
    except OSError:
        pass


DEFAULT_REFRESH_SECONDS = 30
MIN_REFRESH_SECONDS = 5  # Keep a typo from hammering the API.


def refresh_seconds() -> float:
    """The saved dashboard refresh rate, or the default when it is missing or not a number."""
    value = load().get("refresh_seconds")
    if isinstance(value, bool) or not isinstance(value, int | float):
        return DEFAULT_REFRESH_SECONDS
    return max(value, MIN_REFRESH_SECONDS)
