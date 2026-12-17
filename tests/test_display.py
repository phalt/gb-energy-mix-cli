from io import StringIO

import pytest
from rich.console import Console

from gbeng.display import allocate, render
from tests.factories import make_grid


def text_of(renderable, width: int = 100) -> str:
    buf = StringIO()
    Console(file=buf, width=width, color_system=None).print(renderable)
    return buf.getvalue()


def test_render_shows_intensity_and_index():
    out = text_of(render(make_grid({0: (120, 135, "moderate"), 1: (90, None, "low")})))
    assert "135 gCO₂/kWh moderate" in out
    assert "(forecast)" not in out.splitlines()[1]


def test_render_labels_forecast_intensity():
    out = text_of(render(make_grid({0: (120, None, "moderate")})))
    assert "120 gCO₂/kWh moderate (forecast)" in out


def test_render_lists_every_fuel_with_share():
    out = text_of(render(make_grid()))
    for line in ("wind", "47.0%", "gas", "29.0%", "coal", "0.0%"):
        assert line in out


def test_render_shows_greenest_window_in_local_time():
    forecast = {i: (200, None, "high") for i in range(0, 48)}
    forecast |= {i: (50, None, "low") for i in range(6, 10)}  # 15:00Z-17:00Z
    out = text_of(render(make_grid(forecast)))
    assert "Greenest 2 hours ahead: 15:00–17:00, average 50 gCO₂/kWh" in out


def test_render_says_when_greenest_window_is_tomorrow():
    forecast = {i: (200, None, "high") for i in range(0, 48)}
    forecast |= {i: (50, None, "low") for i in range(30, 34)}  # 03:00Z-05:00Z next day
    out = text_of(render(make_grid(forecast)))
    assert "Greenest 2 hours ahead: tomorrow 03:00–05:00" in out


def test_render_shows_data_period_and_now_marker():
    out = text_of(render(make_grid()))
    assert "Mix for 12:00–12:30" in out
    assert "▲now" in out


@pytest.mark.parametrize("width", [40, 80, 160])
def test_render_fits_terminal_width(width):
    lines = text_of(render(make_grid()), width=width).splitlines()
    assert max(len(line) for line in lines) <= width


@pytest.mark.parametrize(
    ("shares", "cells", "expected"),
    [
        ([50, 50], 10, [5, 5]),
        ([33.3, 33.3, 33.4], 10, [3, 3, 4]),
        ([60, 25, 15], 8, [5, 2, 1]),
        ([0, 0], 5, [0, 0]),
    ],
)
def test_allocate_fills_exactly(shares, cells, expected):
    assert allocate(shares, cells) == expected


def test_blank_line_between_mix_strip_and_fuel_bars():
    lines = text_of(render(make_grid())).splitlines()
    strip = next(i for i, line in enumerate(lines) if "█" in line or "▀" in line or "▄" in line)
    assert lines[strip + 1].strip("│ ") == ""
