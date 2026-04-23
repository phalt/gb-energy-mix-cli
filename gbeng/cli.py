import time
from datetime import datetime

import click
import httpx
from rich.console import Console
from rich.live import Live

from gbeng.api import fetch_generation, fetch_intensity
from gbeng.display import render

FETCH_INTERVAL = 300  # API updates every 30 min; poll every 5
RENDER_INTERVAL = 2


@click.group()
def main():
    """GB electricity grid mix in your terminal."""


@main.command()
@click.option("--live", is_flag=True, help="Refresh continuously until Ctrl+C.")
def mix(live: bool):
    """Show the current GB generation mix and carbon intensity."""
    console = Console()

    try:
        generation = fetch_generation()
        intensity = fetch_intensity()
    except httpx.HTTPError as exc:
        raise click.ClickException(f"Failed to fetch data: {exc}") from exc

    fetched_at = datetime.now()

    if not live:
        console.print(render(generation, intensity, fetched_at))
        return

    last_fetch = time.monotonic()
    with Live(render(generation, intensity, fetched_at), console=console, refresh_per_second=1) as live_display:
        while True:
            time.sleep(RENDER_INTERVAL)
            if time.monotonic() - last_fetch > FETCH_INTERVAL:
                try:
                    generation = fetch_generation()
                    intensity = fetch_intensity()
                    fetched_at = datetime.now()
                except httpx.HTTPError:
                    pass  # keep showing stale data
                last_fetch = time.monotonic()
            live_display.update(render(generation, intensity, fetched_at))
