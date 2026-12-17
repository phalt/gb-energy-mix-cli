from dataclasses import dataclass
from datetime import datetime

from rich.bar import Bar
from rich.console import Console, ConsoleOptions, Group, RenderResult
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from gbeng.grid import PERIOD, Grid, IntensityPeriod, MixPeriod, ordered_fuels

# Hex, not ANSI names: terminal themes (and Textual) remap ANSI colours, which made gas and nuclear identical.
FUEL_COLOURS = {
    "gas": "#e4572e",
    "coal": "#707070",
    "biomass": "#a6713c",
    "nuclear": "#b07cff",
    "hydro": "#2ec4f1",
    "imports": "#4f6bed",
    "other": "#c8c8c8",
    "wind": "#3ddc84",
    "solar": "#ffd23f",
}

INTENSITY_COLOURS = {
    "very low": "#2ecc71",
    "low": "#9be15d",
    "moderate": "#ffd23f",
    "high": "#f39c12",
    "very high": "#e74c3c",
}

BLOCKS = " ▁▂▃▄▅▆▇█"
TICK_HOURS = 6


def render(grid: Grid) -> Panel:
    current = grid.current_mix
    return Panel(
        Group(
            _headline(grid),
            Text(),
            MixStrip(current.mix),
            Text(),  # A gap, so the strip and the first table bar do not touch.
            _mix_table(current.mix),
            Text("\nGeneration mix, last 24 hours", style="bold"),
            MixHistoryChart(grid.mix_history),
            _legend(ordered_fuels(current.mix)),
            Text("\nCarbon intensity, last 24 hours and forecast (gCO₂/kWh)", style="bold"),
            IntensityChart(grid.intensity, grid.fetched_at),
            Text(),
            _footer(current, grid.fetched_at),
        ),
        title="[bold]GB Electricity Grid[/bold]",
    )


def _headline(grid: Grid) -> Text:
    now = grid.current_intensity
    text = Text.assemble(
        ("Carbon intensity ", "bold"),
        (f"{now.value} gCO₂/kWh ", "bold"),
        (now.index, INTENSITY_COLOURS.get(now.index, FUEL_COLOURS["other"])),
        (" (forecast)" if now.is_forecast else "", "dim"),
    )
    window = grid.greenest_window()
    if window:
        text.append("\nGreenest 2 hours ahead: ", style="bold")
        day = "tomorrow " if window.start.astimezone().date() > grid.fetched_at.astimezone().date() else ""
        text.append(f"{day}{clock(window.start)}–{clock(window.end)}, average {window.mean:.0f} gCO₂/kWh")
    return text


def _mix_table(mix: dict[str, float]) -> Table:
    table = Table(box=None, expand=True, show_header=False, padding=(0, 1, 0, 0))
    table.add_column("Fuel", style="bold")
    table.add_column("Share", justify="right")
    table.add_column("Bar", ratio=1)
    for fuel, perc in sorted(mix.items(), key=lambda item: -item[1]):
        table.add_row(fuel, f"{perc:.1f}%", Bar(100, 0, perc, color=_colour(fuel)))
    return table


def _legend(fuels: list[str]) -> Text:
    return Text("  ").join(Text.assemble(("■ ", _colour(f)), (f, "dim")) for f in fuels)


def _footer(current: MixPeriod, fetched_at: datetime) -> Text:
    return Text(
        f"Mix for {clock(current.start)}–{clock(current.start + PERIOD)} · "
        f"fetched {clock(fetched_at)} · data from api.carbonintensity.org.uk",
        style="dim",
    )


@dataclass(frozen=True)
class MixStrip:
    """One full-width bar split by fuel share."""

    mix: dict[str, float]

    def __rich_console__(self, console: Console, options: ConsoleOptions) -> RenderResult:
        fuels = ordered_fuels(self.mix)
        cells = allocate([self.mix[f] for f in fuels], options.max_width)
        yield Text.assemble(*(("█" * n, _colour(f)) for f, n in zip(fuels, cells, strict=True)))


@dataclass(frozen=True)
class MixHistoryChart:
    """Stacked columns, one per half-hour, low-carbon fuels at the bottom."""

    periods: tuple[MixPeriod, ...]
    height: int = 10

    def __rich_console__(self, console: Console, options: ConsoleOptions) -> RenderResult:
        periods = self.periods[-options.max_width :]
        col = max(1, options.max_width // len(periods))
        columns = []
        for period in periods:
            fuels = ordered_fuels(period.mix)
            cells = allocate([period.mix[f] for f in fuels], self.height)
            columns.append([_colour(f) for f, n in zip(fuels, cells, strict=True) for _ in range(n)])
        for level in reversed(range(self.height)):
            yield Text.assemble(*(("█" * col, column[level]) for column in columns))
        yield _time_axis([p.start for p in periods], col, options.max_width)


@dataclass(frozen=True)
class IntensityChart:
    """Columns coloured by intensity index. Forecast periods are dimmed."""

    periods: tuple[IntensityPeriod, ...]
    now: datetime
    height: int = 8

    def __rich_console__(self, console: Console, options: ConsoleOptions) -> RenderResult:
        peak = max(p.value for p in self.periods) or 1
        label = f" {peak}"
        width = options.max_width - len(label)
        periods = self.periods[-width:]
        col = max(1, width // len(periods))
        for level in reversed(range(self.height)):
            row = Text()
            for p in periods:
                eighths = round(p.value / peak * self.height * 8) - level * 8
                style = INTENSITY_COLOURS.get(p.index, FUEL_COLOURS["other"]) + (" dim" if p.is_forecast else "")
                row.append(BLOCKS[max(0, min(8, eighths))] * col, style=style)
            if level == self.height - 1:
                row.append(label, style="dim")
            yield row
        now = next((i for i, p in enumerate(periods) if p.start <= self.now < p.start + PERIOD), None)
        yield _time_axis([p.start for p in periods], col, width, now)


def allocate(shares: list[float], cells: int) -> list[int]:
    """Split `cells` in proportion to `shares` so the parts sum to exactly `cells`."""
    total = sum(shares)
    if total <= 0:
        return [0] * len(shares)
    exact = [s / total * cells for s in shares]
    counts = [int(e) for e in exact]
    by_remainder = sorted(range(len(shares)), key=lambda i: exact[i] - counts[i], reverse=True)
    for i in by_remainder[: cells - sum(counts)]:
        counts[i] += 1
    return counts


def _time_axis(starts: list[datetime], col: int, width: int, now: int | None = None) -> Text:
    """Hour labels every TICK_HOURS in local time, plus an optional marker under the `now` column."""
    axis = [" "] * width
    marks = [(now * col, "▲now")] if now is not None else []
    for i, start in enumerate(starts):
        local = start.astimezone()
        if local.minute == 0 and local.hour % TICK_HOURS == 0:
            marks.append((i * col, f"{local:%H:%M}"))
    for at, label in marks:
        span = range(at, at + len(label) + 1)
        if span.stop <= width + 1 and all(axis[j] == " " for j in span if j < width):
            axis[at : at + len(label)] = label
    return Text("".join(axis), style="dim")


def clock(moment: datetime) -> str:
    return f"{moment.astimezone():%H:%M}"


def _colour(fuel: str) -> str:
    return FUEL_COLOURS.get(fuel, FUEL_COLOURS["other"])
