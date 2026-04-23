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
@click.option("--once", is_flag=True, help="Print once and exit instead of running live.")
def mix(once: bool):
    """Show the current GB generation mix and carbon intensity."""
    console = Console()

    try:
        generation = fetch_generation()
        intensity = fetch_intensity()
    except httpx.HTTPError as exc:
        raise click.ClickException(f"Failed to fetch data: {exc}") from exc

    fetched_at = datetime.now()

    if once:
        console.print(render(generation, intensity, fetched_at))
        return

    last_fetch = time.monotonic()
    with Live(render(generation, intensity, fetched_at), console=console, refresh_per_second=1) as live:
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
            live.update(render(generation, intensity, fetched_at))
