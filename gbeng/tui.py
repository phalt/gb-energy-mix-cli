from collections.abc import Callable

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Footer, Header, Static

from gbeng import config
from gbeng.api import GridError, fetch_grid
from gbeng.display import clock, render
from gbeng.grid import Grid

REFRESH_SECONDS = 300  # The API publishes every 30 minutes.


class GridApp(App):
    TITLE = "gbeng"
    BINDINGS = [
        ("r", "refresh", "Refresh"),
        ("q", "quit", "Quit"),
        Binding("ctrl+c", "quit", show=False, priority=True),  # gbeng users expect Ctrl+C to exit.
    ]
    CSS = "VerticalScroll { padding: 0 1; }"

    def __init__(self, fetch: Callable[[], Grid] = fetch_grid, refresh_seconds: float = REFRESH_SECONDS):
        super().__init__()
        self._fetch = fetch
        self._refresh_seconds = refresh_seconds

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Static("Loading…", id="grid")
        yield Footer()

    def on_mount(self) -> None:
        saved = config.load().get("theme")
        if saved in self.available_themes:
            self.theme = saved
        self.theme_changed_signal.subscribe(self, lambda theme: config.save(theme=theme.name))
        self.action_refresh()
        self.set_interval(self._refresh_seconds, self.action_refresh)

    def action_refresh(self) -> None:
        self.sub_title = "Refreshing…"
        self._load()

    @work(thread=True, exclusive=True)
    def _load(self) -> None:
        try:
            grid = self._fetch()
        except GridError as exc:
            self.call_from_thread(self._failed, str(exc))
        else:
            self.call_from_thread(self._show, grid)

    def _show(self, grid: Grid) -> None:
        self.query_one("#grid", Static).update(render(grid))
        self.sub_title = f"Updated {clock(grid.fetched_at)}"

    def _failed(self, message: str) -> None:
        self.notify(message, title="Refresh failed", severity="error")
        self.sub_title = "Refresh failed, press r to retry"
