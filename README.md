# gbeng

The GB electricity generation mix, carbon intensity and 24-hour forecast in your terminal.

Data comes from the free [NESO Carbon Intensity API](https://api.carbonintensity.org.uk). You do not need an API key.

![The gbeng live dashboard](docs/dashboard.png)

## Install

```bash
uv tool install gbeng
```

Or run it without installing:

```bash
uvx gbeng
```

`pip install gbeng` also works. gbeng needs Python 3.14.

## Usage

Open the live dashboard. It fetches new data every 30 seconds. Press `r` to refresh now and `q` to quit. Press Ctrl+P to change the theme; gbeng remembers it for next time.

Settings live in `~/.config/gbeng/config.json` (or `$XDG_CONFIG_HOME/gbeng/config.json`):

```json
{
  "theme": "nord",
  "refresh_seconds": 60
}
```

`refresh_seconds` sets how often the dashboard fetches new data. The minimum is 5.

```bash
gbeng
```

Print a snapshot and exit:

```bash
gbeng snapshot
```

Both show:

- The current carbon intensity, and whether it is a measured value or a forecast.
- The greenest 2-hour window in the next 24 hours. Use it to decide when to run the dishwasher or charge the car.
- The current generation mix, one bar per fuel.
- The generation mix for the last 24 hours, stacked with low-carbon fuels at the bottom.
- Carbon intensity for the last 24 hours and the forecast for the next 24 hours. Forecast values are dimmed.

Times are in your local time zone.

## Development

```bash
git clone https://github.com/phalt/gb-energy-mix-cli
cd gb-energy-mix-cli
make install
make test
make lint
```

See [RELEASING.md](RELEASING.md) to publish a new version, and [CHANGELOG.md](CHANGELOG.md) for what changed.

## Licence

MIT
