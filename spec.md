# gbeng spec

A CLI that shows the GB electricity generation mix and carbon intensity in the terminal, from the NESO Carbon Intensity API.

## Commands

```
gbeng              # live dashboard (Textual) until q or Ctrl+C
gbeng snapshot     # print a snapshot and exit
gbeng --version
```

## Data source

All data comes from `https://api.carbonintensity.org.uk`. Each fetch makes two requests:

- `/generation/{now-24h}/{now}`: the generation mix for each half-hour period in the last 24 hours. The latest period is the current mix.
- `/intensity/{now-24h}/{now+24h}`: carbon intensity per half-hour period. Past periods have an `actual` value. Future periods have only a `forecast`.

`gbeng.api.fetch_grid()` parses both responses into a `gbeng.grid.Grid`. Any HTTP error or unexpected response becomes a `GridError`. Nothing past the API boundary reads raw JSON.

The API publishes every 30 minutes. The live dashboard fetches every `refresh_seconds` (default 30, minimum 5) in a worker thread, so the UI never blocks. If a fetch fails, the dashboard keeps the last good data and shows a notification.

## Display

`gbeng.display.render(grid)` is a pure function that returns a `rich.panel.Panel`. The snapshot prints it and the dashboard shows it. The panel contains:

1. **Headline.** Current carbon intensity, its index label, and "(forecast)" when no actual value exists yet. Below it, the greenest 2-hour window in the next 24 hours.
2. **Mix strip.** One full-width bar split by fuel share.
3. **Mix table.** One row per fuel, sorted by share, with a bar scaled to 100%.
4. **Mix history.** Stacked columns for the last 24 hours. Fuels stack in `FUEL_ORDER` (low-carbon at the bottom, fossil at the top).
5. **Intensity chart.** Columns for the last 24 hours and the next 24 hours, coloured by index. Forecast columns are dimmed. A `▲now` marker sits under the current period.
6. **Footer.** The half-hour period of the mix, the fetch time, and attribution.

All charts size to the terminal width. Times show in the local time zone.

Colours are hex values, not ANSI names, because terminal themes and Textual remap ANSI colours. See `FUEL_COLOURS` and `INTENSITY_COLOURS` in `gbeng/display.py`.

## Settings

The dashboard saves the theme picked in the command palette (Ctrl+P) to `$XDG_CONFIG_HOME/gbeng/config.json` (default `~/.config/gbeng/config.json`), and applies it on the next run. The same file can set `refresh_seconds`. `gbeng.config` reads and writes this file. A missing, broken or unwritable file is ignored. An unknown theme name or a non-number refresh rate is ignored.

## Non-goals

- No scraping of third-party websites.
- No cache or other persistent state, apart from the settings file below.

## Ideas

- Regional view from the `/regional` endpoint, by postcode.
- `--json` output for scripts.
- Longer history (up to 14 days per request).
