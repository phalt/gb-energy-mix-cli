# gbeng

Pretty-print the GB electricity generation mix in your terminal.

Data comes from the free, unauthenticated [NESO Carbon Intensity API](https://api.carbonintensity.org.uk). No API key needed.

## Install

```bash
pip install gbeng
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install gbeng
```

Note that if you use `uv` you don't even need to install it, just run `uvx`!

## Usage

Print current mix and exit:

```bash
gbeng mix
```

Live display (refreshes every 2 seconds, re-fetches data every 5 minutes):

```bash
gbeng mix --live
```

## Example output

![https://paulwrites.software/assets/gb-eng.png](https://paulwrites.software/assets/gb-eng.png)

## Development

```bash
git clone https://github.com/phalt/gb-energy-mix-cli
cd gb-energy-mix-cli
make install
make test
```

## Licence

MIT
