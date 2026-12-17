from click.testing import CliRunner

from gbeng import cli, tui
from gbeng.api import GridError
from tests.factories import make_grid


def test_snapshot_prints_grid(monkeypatch):
    monkeypatch.setattr(cli, "fetch_grid", make_grid)
    result = CliRunner().invoke(cli.main, ["snapshot"])
    assert result.exit_code == 0
    assert "GB Electricity Grid" in result.output
    assert "150 gCO₂/kWh" in result.output


def test_snapshot_reports_api_failure(monkeypatch):
    def broken():
        raise GridError("Could not reach the Carbon Intensity API: boom")

    monkeypatch.setattr(cli, "fetch_grid", broken)
    result = CliRunner().invoke(cli.main, ["snapshot"])
    assert result.exit_code == 1
    assert "Error: Could not reach the Carbon Intensity API: boom" in result.output


def test_version():
    result = CliRunner().invoke(cli.main, ["--version"])
    assert result.exit_code == 0
    assert "version" in result.output


def test_no_command_opens_dashboard(monkeypatch):
    runs = []
    monkeypatch.setattr(tui.GridApp, "run", lambda self: runs.append(self))
    result = CliRunner().invoke(cli.main, [])
    assert result.exit_code == 0
    assert len(runs) == 1


def test_mix_command_is_gone():
    result = CliRunner().invoke(cli.main, ["mix"])
    assert result.exit_code == 2
