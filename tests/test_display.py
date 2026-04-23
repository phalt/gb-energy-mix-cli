from datetime import datetime
from io import StringIO

from rich.console import Console
from rich.panel import Panel

from gbeng.display import render


def render_to_str(panel: Panel) -> str:
    buf = StringIO()
    console = Console(file=buf, width=120, highlight=False)
    console.print(panel)
    return buf.getvalue()


SAMPLE_GENERATION = [
    {"fuel": "wind", "perc": 35.2},
    {"fuel": "gas", "perc": 28.1},
    {"fuel": "nuclear", "perc": 20.0},
    {"fuel": "solar", "perc": 8.5},
    {"fuel": "imports", "perc": 5.0},
    {"fuel": "hydro", "perc": 2.1},
    {"fuel": "biomass", "perc": 1.1},
]

SAMPLE_INTENSITY = {
    "actual": 142,
    "forecast": 150,
    "index": "moderate",
}


def test_render_returns_panel():
    result = render(SAMPLE_GENERATION, SAMPLE_INTENSITY, datetime(2026, 4, 23, 12, 0, 0))
    assert isinstance(result, Panel)


def test_render_uses_actual_intensity():
    result = render(SAMPLE_GENERATION, SAMPLE_INTENSITY, datetime(2026, 4, 23, 12, 0, 0))
    assert "142" in render_to_str(result)


def test_render_falls_back_to_forecast_when_no_actual():
    intensity = {"actual": None, "forecast": 150, "index": "low"}
    result = render(SAMPLE_GENERATION, intensity, datetime(2026, 4, 23, 12, 0, 0))
    assert "150" in render_to_str(result)
