import asyncio

import pytest
from textual.widgets import Static

from gbeng import config
from gbeng.api import GridError
from gbeng.tui import GridApp
from tests.factories import make_grid


class FakeApi:
    def __init__(self, *results):
        self.results = list(results)
        self.calls = 0

    def __call__(self):
        self.calls += 1
        result = self.results[min(self.calls, len(self.results)) - 1]
        if isinstance(result, Exception):
            raise result
        return result


def shown(app: GridApp) -> str:
    return str(app.query_one("#grid", Static).render())


async def settle(app, pilot):
    await app.workers.wait_for_complete()
    await pilot.pause()


def test_dashboard_loads_and_refreshes_on_r():
    api = FakeApi(make_grid())

    async def run():
        app = GridApp(fetch=api)
        async with app.run_test(size=(100, 60)) as pilot:
            await settle(app, pilot)
            assert app.sub_title == "Updated 12:10"
            await pilot.press("r")
            await settle(app, pilot)
            assert api.calls == 2

    asyncio.run(run())


def test_dashboard_keeps_last_data_when_refresh_fails():
    api = FakeApi(make_grid(), GridError("API down"))

    async def run():
        app = GridApp(fetch=api)
        async with app.run_test(size=(100, 60)) as pilot:
            await settle(app, pilot)
            before = app.query_one("#grid", Static).content
            await pilot.press("r")
            await settle(app, pilot)
            assert app.query_one("#grid", Static).content is before
            assert app.sub_title == "Refresh failed, press r to retry"

    asyncio.run(run())


@pytest.mark.parametrize("key", ["q", "ctrl+c"])
def test_quit_keys_exit(key):
    async def run():
        app = GridApp(fetch=FakeApi(make_grid()))
        async with app.run_test() as pilot:
            await pilot.press(key)
            await pilot.pause()
            return app.is_running

    assert asyncio.run(run()) is False


def test_saved_theme_is_applied_and_changes_are_saved():
    config.save(theme="nord")

    async def run():
        app = GridApp(fetch=FakeApi(make_grid()))
        async with app.run_test() as pilot:
            await pilot.pause()
            assert app.theme == "nord"
            app.theme = "dracula"
            await pilot.pause()

    asyncio.run(run())
    assert config.load() == {"theme": "dracula"}


def test_unknown_saved_theme_is_ignored():
    config.save(theme="no-such-theme")

    async def run():
        app = GridApp(fetch=FakeApi(make_grid()))
        async with app.run_test() as pilot:
            await pilot.pause()
            return app.theme

    assert asyncio.run(run()) == "textual-dark"


def test_refresh_rate_comes_from_config():
    config.save(refresh_seconds=45)
    assert GridApp(fetch=FakeApi(make_grid()))._refresh_seconds == 45
