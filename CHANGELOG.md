# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/). Versions before 0.3.0 are not listed.

## [Unreleased]

## [0.4.0] - 2026-12-17

### Fixed

- A blank line now separates the mix strip from the per-fuel bars. They used to touch.

### Changed

- `gbeng` with no command opens the live dashboard. `gbeng mix --live` is removed.
- `gbeng mix` is renamed to `gbeng snapshot`. There is no `mix` alias.

### Added

- The dashboard remembers the theme you pick (Ctrl+P) in `~/.config/gbeng/config.json`.
- `refresh_seconds` in the same file sets how often the dashboard fetches. The default is now 30 seconds (was 5 minutes) and the minimum is 5.

## [0.3.0] - 2026-12-17

### Added

- `gbeng mix --live` is a Textual dashboard. It fetches every 5 minutes in the background, `r` refreshes now, and `q` or Ctrl+C quits. If a fetch fails, it keeps showing the last good data.
- The greenest 2-hour window in the next 24 hours.
- A stacked chart of the generation mix for the last 24 hours.
- A carbon intensity chart for the last 24 hours and the forecast for the next 24 hours.
- A full-width bar of the current mix.
- `gbeng --version`.
- `RELEASING.md`, a step-by-step publishing runbook. `make release` now checks the branch and working tree and runs lint and tests first.

### Changed

- `gbeng mix` prints the same charts as the dashboard.
- Fuel and intensity colours are hex values. Gas and nuclear looked the same in many terminal themes.
- Times are shown in your local time zone, and the footer shows the half-hour period of the data.

### Fixed

- Ctrl+C in live mode printed a traceback.
- A slow fetch froze the live display, and a malformed API response crashed it.
- Bars overflowed narrow terminals.
- A forecast intensity was shown as if it were measured.
