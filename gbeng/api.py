from datetime import UTC, datetime, timedelta
from importlib.metadata import version

import httpx

from gbeng.grid import Grid, IntensityPeriod, MixPeriod

API_BASE = "https://api.carbonintensity.org.uk"
HISTORY = timedelta(hours=24)
FORECAST = timedelta(hours=24)


class GridError(Exception):
    """The API could not be reached or returned data we cannot read."""


def fetch_grid(now: datetime | None = None) -> Grid:
    now = now or datetime.now(UTC)
    since = _fmt(now - HISTORY)
    headers = {"User-Agent": f"gbeng/{version('gbeng')}"}
    try:
        with httpx.Client(base_url=API_BASE, timeout=10, headers=headers) as client:
            generation = _get(client, f"/generation/{since}/{_fmt(now)}")
            intensity = _get(client, f"/intensity/{since}/{_fmt(now + FORECAST)}")
        return Grid(
            mix_history=_parse_mix(generation),
            intensity=_parse_intensity(intensity),
            fetched_at=now,
        )
    except httpx.HTTPError as exc:
        raise GridError(f"Could not reach the Carbon Intensity API: {exc}") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise GridError(f"Unexpected response from the Carbon Intensity API: {exc!r}") from exc


def _get(client: httpx.Client, path: str) -> list[dict]:
    response = client.get(path)
    response.raise_for_status()
    data = response.json()["data"]
    if not data:
        raise ValueError(f"no data for {path}")
    return data


def _parse_mix(data: list[dict]) -> tuple[MixPeriod, ...]:
    periods = {
        datetime.fromisoformat(row["from"]): {fuel["fuel"]: float(fuel["perc"]) for fuel in row["generationmix"]}
        for row in data
    }
    return tuple(MixPeriod(start, mix) for start, mix in sorted(periods.items()))


def _parse_intensity(data: list[dict]) -> tuple[IntensityPeriod, ...]:
    periods = {}
    for row in data:
        reading = row["intensity"]
        actual = reading["actual"]
        periods[datetime.fromisoformat(row["from"])] = (
            int(reading["forecast"]),
            None if actual is None else int(actual),
            str(reading["index"]),
        )
    return tuple(IntensityPeriod(start, *values) for start, values in sorted(periods.items()))


def _fmt(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ")
