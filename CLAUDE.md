# CLAUDE.md

## Project overview

`gbeng` is a CLI that shows the GB electricity generation mix, carbon intensity and forecast in the terminal, as a snapshot or a live Textual dashboard. See `spec.md` for the full specification.

## Reference project

All structural decisions (layout, tooling, conventions) follow [phalt/paulblish](https://github.com/phalt/paulblish). When in doubt about "how should this be structured?" — do it the way paulblish does it.

## Project conventions

- **Package layout:** Flat layout with `gbeng/` at repo root (not `src/`).
- **Dependency management:** `uv` for everything. `uv.lock` committed. `.python-version` pinning Python 3.14.
- **Build backend:** `hatchling` in `pyproject.toml`.
- **Linting/formatting:** `ruff` configured in `pyproject.toml`. Line length 120, target Python 3.14.
- **Tests:** `pytest` in `tests/` at repo root.
- **Makefile:** `make install`, `make test`, `make lint`, `make format`, `make clean`.
- **CLI entrypoint:** `gbeng` → `gbeng.cli:main` (click group).

## Key rules

- Every implementation change must include tests.
- Every user-visible change gets a line under `## [Unreleased]` in `CHANGELOG.md`.
- No scraping — use `https://api.carbonintensity.org.uk` directly.
- API fetches use `httpx` (sync client). No async.
- Display is built with `rich`. Charts are custom rich renderables. Do not add `plotext` unless the user asks.
- The live dashboard is a `textual` app. It shows `render()` output and adds keys and refresh only.
- `display.render()` must be a pure function — takes a `Grid`, returns a `rich.panel.Panel`.
- Parse API JSON into `gbeng.grid` types in `api.py` only. Everything else uses those types.

## Development commands

```bash
make install        # uv sync
make test           # uv run pytest
make lint           # uv run ruff check .
make format         # uv run ruff format .
make clean          # remove __pycache__, dist, egg-info
make release        # publish to PyPI; see RELEASING.md
uv run gbeng              # live dashboard
uv run gbeng snapshot     # print current mix and exit
```

## Architecture

- `grid.py` — domain types (`Grid`, `MixPeriod`, `IntensityPeriod`) and pure helpers such as `greenest_window()`
- `api.py` — `fetch_grid()` using httpx; raises `GridError` for any network or response problem
- `display.py` — `render(grid)` → `rich.panel.Panel`, plus the chart renderables
- `tui.py` — `GridApp`, the Textual live dashboard
- `config.py` — load and save the settings file (`~/.config/gbeng/config.json`)
- `cli.py` — click entry point (`main` group opens the dashboard, `snapshot` command)
