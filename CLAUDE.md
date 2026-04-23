# CLAUDE.md

## Project overview

`gbeng` is a CLI tool that pretty-prints the current GB electricity generation mix in the terminal. See `spec.md` for the full specification.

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
- No scraping — use `https://api.carbonintensity.org.uk` directly.
- API fetches use `httpx` (sync client). No async.
- Display is built with `rich`. Do not add `plotext` unless the user asks.
- `display.render()` must be a pure function — takes data, returns a `rich.panel.Panel`.

## Development commands

```bash
make install        # uv sync
make test           # uv run pytest
make lint           # uv run ruff check .
make format         # uv run ruff format .
make clean          # remove __pycache__, dist, egg-info
uv run gbeng mix          # print current mix and exit
uv run gbeng mix --live   # live-refreshing display
```

## Implementation progress

Current phase: **Complete — all phases shipped**

After completing each phase, check it off in `spec.md` and update the current phase note here.

## Architecture

- `cli.py` — click entry point (`main` group, `mix` command)
- `api.py` — `fetch_generation()`, `fetch_intensity()` using httpx
- `display.py` — `render(generation, intensity, fetched_at)` → `rich.panel.Panel`
