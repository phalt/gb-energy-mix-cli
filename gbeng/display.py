from datetime import datetime

from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

FUEL_COLOURS = {
    "gas": "red",
    "coal": "bright_black",
    "biomass": "yellow",
    "nuclear": "magenta",
    "hydro": "cyan",
    "imports": "blue",
    "other": "white",
    "wind": "green",
    "solar": "bright_yellow",
}

INTENSITY_COLOURS = {
    "very low": "bright_green",
    "low": "green",
    "moderate": "yellow",
    "high": "red",
    "very high": "bright_red",
}


def render(generation: list[dict], intensity: dict, fetched_at: datetime) -> Panel:
    mix = Table(title="Generation mix", expand=True)
    mix.add_column("Fuel")
    mix.add_column("Share", justify="right")
    mix.add_column("", ratio=1)

    for row in sorted(generation, key=lambda r: -r["perc"]):
        fuel, perc = row["fuel"], row["perc"]
        bar = "█" * int(perc)
        colour = FUEL_COLOURS.get(fuel, "white")
        mix.add_row(fuel, f"{perc:.1f}%", Text(bar, style=colour))

    idx = intensity["index"]
    actual = intensity.get("actual") or intensity.get("forecast", "?")
    header = Text.assemble(
        ("Carbon intensity: ", "bold"),
        (f"{actual} gCO₂/kWh ", "bold"),
        (f"({idx})", INTENSITY_COLOURS.get(idx, "white")),
    )

    footer = Text(
        f"Fetched {fetched_at:%Y-%m-%d %H:%M:%S} · data from api.carbonintensity.org.uk · Ctrl+C to quit",
        style="dim",
    )

    return Panel(Group(header, mix, footer), title="[bold]GB Electricity Grid[/bold]")
