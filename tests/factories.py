from datetime import UTC, datetime

from gbeng.grid import PERIOD, Grid, IntensityPeriod, MixPeriod

NOW = datetime(2026, 12, 17, 12, 10, tzinfo=UTC)
CURRENT = datetime(2026, 12, 17, 12, 0, tzinfo=UTC)

CURRENT_MIX = {
    "biomass": 7.0,
    "coal": 0.0,
    "imports": 0.5,
    "gas": 29.0,
    "nuclear": 9.5,
    "other": 0.0,
    "hydro": 1.0,
    "solar": 6.0,
    "wind": 47.0,
}


def make_grid(intensities: dict[int, tuple[int, int | None, str]] | None = None) -> Grid:
    """48 mix periods ending at CURRENT, and intensity for 24h either side, keyed by offset from CURRENT."""
    mix = tuple(MixPeriod(CURRENT + i * PERIOD, CURRENT_MIX) for i in range(-47, 1))
    intensities = intensities or {i: (150, 150 if i <= 0 else None, "moderate") for i in range(-48, 48)}
    periods = tuple(IntensityPeriod(CURRENT + i * PERIOD, *v) for i, v in sorted(intensities.items()))
    return Grid(mix_history=mix, intensity=periods, fetched_at=NOW)
