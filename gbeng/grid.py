from dataclasses import dataclass
from datetime import datetime, timedelta

PERIOD = timedelta(minutes=30)

# Bottom-to-top stacking order for charts: low-carbon first, fossil last.
FUEL_ORDER = ("nuclear", "wind", "solar", "hydro", "biomass", "imports", "other", "gas", "coal")


@dataclass(frozen=True, slots=True)
class MixPeriod:
    start: datetime
    mix: dict[str, float]  # fuel -> percentage share


@dataclass(frozen=True, slots=True)
class IntensityPeriod:
    start: datetime
    forecast: int
    actual: int | None
    index: str

    @property
    def value(self) -> int:
        return self.forecast if self.actual is None else self.actual

    @property
    def is_forecast(self) -> bool:
        return self.actual is None


@dataclass(frozen=True, slots=True)
class Window:
    start: datetime
    end: datetime
    mean: float


@dataclass(frozen=True, slots=True)
class Grid:
    mix_history: tuple[MixPeriod, ...]  # oldest first, never empty
    intensity: tuple[IntensityPeriod, ...]  # oldest first, past and forecast, never empty
    fetched_at: datetime

    @property
    def current_mix(self) -> MixPeriod:
        return self.mix_history[-1]

    @property
    def current_intensity(self) -> IntensityPeriod:
        """The period containing `fetched_at`, or the latest one before it."""
        past = [p for p in self.intensity if p.start <= self.fetched_at]
        return past[-1] if past else self.intensity[0]

    def greenest_window(self, hours: int = 2) -> Window | None:
        """The upcoming run of `hours` with the lowest mean forecast intensity."""
        size = int(timedelta(hours=hours) / PERIOD)
        upcoming = [p for p in self.intensity if p.start + PERIOD > self.fetched_at]
        if len(upcoming) < size:
            return None
        best = min(range(len(upcoming) - size + 1), key=lambda i: sum(p.value for p in upcoming[i : i + size]))
        run = upcoming[best : best + size]
        return Window(run[0].start, run[-1].start + PERIOD, sum(p.value for p in run) / size)


def ordered_fuels(mix: dict[str, float]) -> list[str]:
    """Fuels in stacking order. Unknown fuels from the API go just before gas."""
    known = [f for f in FUEL_ORDER if f in mix]
    unknown = sorted(f for f in mix if f not in FUEL_ORDER)
    split = known.index("gas") if "gas" in known else len(known)
    return known[:split] + unknown + known[split:]
