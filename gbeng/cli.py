import click
from rich.console import Console

from gbeng.api import GridError, fetch_grid
from gbeng.display import render


@click.group()
@click.version_option(package_name="gbeng")
def main():
    """GB electricity grid mix in your terminal."""


@main.command()
@click.option("--live", is_flag=True, help="Open the live dashboard. It refreshes every 5 minutes.")
def mix(live: bool):
    """Show the GB generation mix, carbon intensity, and the next 24 hours of forecast."""
    if live:
        from gbeng.tui import GridApp  # Textual is slow to import; keep the one-shot path fast.

        GridApp().run()
        return

    try:
        grid = fetch_grid()
    except GridError as exc:
        raise click.ClickException(str(exc)) from exc
    Console().print(render(grid))
