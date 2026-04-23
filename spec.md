# gbeng spec

A CLI tool that pretty-prints the current GB electricity generation mix in the terminal, with colour-coded bars and carbon intensity, powered by the NESO Carbon Intensity API.

## Command

```
gbeng mix          # print once and exit (default)
gbeng mix --live   # live-refreshing display until Ctrl+C
```

## Data source

All data comes from the free, unauthenticated NESO Carbon Intensity API at `https://api.carbonintensity.org.uk`.

- `/generation` — current generation mix (fuel type + percentage share)
- `/intensity` — current carbon intensity (gCO₂/kWh + index label)

The API updates every 30 minutes. The live display re-fetches every 5 minutes and re-renders every 2 seconds (so the clock stays live without hammering the API).

## Display

The output is a `rich` panel titled **GB Electricity Grid** containing:

1. **Header line** — carbon intensity in gCO₂/kWh and the index label (very low / low / moderate / high / very high), colour-coded green → red.
2. **Generation mix table** — one row per fuel type, sorted by share descending:
   - Fuel name
   - Percentage share (e.g. `35.2%`)
   - Colour-coded bar made of `█` characters, one per integer percentage point
3. **Footer line** — fetch timestamp and data attribution, dimmed.

### Fuel colours

| Fuel | Colour |
|---|---|
| wind | green |
| solar | bright_yellow |
| nuclear | magenta |
| hydro | cyan |
| biomass | yellow |
| gas | red |
| coal | bright_black |
| imports | blue |
| other | white |

### Intensity index colours

| Index | Colour |
|---|---|
| very low | bright_green |
| low | green |
| moderate | yellow |
| high | red |
| very high | bright_red |

## Phases

- [x] Phase 1 — Project scaffold (pyproject.toml, Makefile, package layout, CLAUDE.md, spec.md)
- [x] Phase 2 — API module (`gbeng/api.py`) with `fetch_generation` and `fetch_intensity`
- [x] Phase 3 — Display module (`gbeng/display.py`) with `render()` returning a `rich` Panel
- [x] Phase 4 — CLI (`gbeng/cli.py`) with `gbeng mix` (live) and `gbeng mix --once`
- [x] Phase 5 — Tests for display rendering and API response parsing
- [x] Phase 6 — README with install instructions and screenshot
- [x] Phase 7 — PyPI publish via GitHub Actions (`deploy.yml`)

## Non-goals

- No scraping of third-party websites (Kate's grid site or Gridwatch)
- No regional breakdown in v1 (NESO does have a `/regional` endpoint — future work)
- No historical charts in v1 (plotext integration possible later)
- No config file or persistent state
