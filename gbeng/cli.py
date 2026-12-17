import click
from rich.console import Console

from gbeng.api import GridError, fetch_grid
from gbeng.display import render


@click.group(invoke_without_command=True)
@click.version_option(package_name="gbeng")
@click.pass_context
def main(ctx: click.Context):
    """GB electricity grid mix in your terminal.

    With no command, open the live dashboard. It refreshes every 30 seconds by default.
    """
    if ctx.invoked_subcommand is None:
        from gbeng.tui import GridApp  # Textual is slow to import; keep the snapshot path fast.

        GridApp().run()


@main.command()
def snapshot():
    """Print the GB generation mix, carbon intensity, and the next 24 hours of forecast, then exit."""
    try:
        grid = fetch_grid()
    except GridError as exc:
        raise click.ClickException(str(exc)) from exc
    Console().print(render(grid))
