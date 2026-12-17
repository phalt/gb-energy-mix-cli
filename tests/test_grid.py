from datetime import datetime

from gbeng.grid import PERIOD, ordered_fuels
from tests.factories import CURRENT, make_grid


def at(offset: int) -> datetime:
    return CURRENT + offset * PERIOD


def test_current_intensity_is_the_period_containing_now():
    grid = make_grid({-1: (100, 110, "low"), 0: (120, None, "moderate"), 1: (90, None, "low")})
    assert grid.current_intensity.start == at(0)
    assert grid.current_intensity.value == 120


def test_intensity_prefers_actual_over_forecast():
    grid = make_grid({0: (120, 135, "moderate")})
    assert grid.current_intensity.value == 135
    assert not grid.current_intensity.is_forecast


def test_greenest_window_finds_lowest_upcoming_run():
    forecast = {i: (200, None, "high") for i in range(0, 48)}
    forecast |= {10: (50, None, "low"), 11: (60, None, "low"), 12: (40, None, "very low"), 13: (70, None, "low")}
    forecast[-5] = (10, 10, "very low")  # past, must be ignored
    grid = make_grid(forecast)

    window = grid.greenest_window(hours=2)

    assert (window.start, window.end) == (at(10), at(14))
    assert window.mean == 55


def test_greenest_window_none_without_enough_forecast():
    assert make_grid({0: (100, None, "low"), 1: (100, None, "low")}).greenest_window(hours=2) is None


def test_ordered_fuels_puts_low_carbon_first_and_unknown_before_gas():
    mix = {"gas": 1, "wind": 1, "storage": 1, "coal": 1, "nuclear": 1}
    assert ordered_fuels(mix) == ["nuclear", "wind", "storage", "gas", "coal"]
