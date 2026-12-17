from datetime import UTC, datetime

import pytest

from gbeng.api import GridError, fetch_grid

NOW = datetime(2026, 12, 17, 12, 10, tzinfo=UTC)
GENERATION_URL = "https://api.carbonintensity.org.uk/generation/2026-12-16T12:10Z/2026-12-17T12:10Z"
INTENSITY_URL = "https://api.carbonintensity.org.uk/intensity/2026-12-16T12:10Z/2026-12-18T12:10Z"

# Shapes copied from live API responses. Rows are deliberately out of order.
GENERATION = {
    "data": [
        {
            "from": "2026-12-17T12:00Z",
            "to": "2026-12-17T12:30Z",
            "generationmix": [{"fuel": "wind", "perc": 46.8}, {"fuel": "gas", "perc": 29}, {"fuel": "coal", "perc": 0}],
        },
        {
            "from": "2026-12-17T11:30Z",
            "to": "2026-12-17T12:00Z",
            "generationmix": [{"fuel": "wind", "perc": 48}, {"fuel": "gas", "perc": 28.1}, {"fuel": "coal", "perc": 0}],
        },
    ]
}
INTENSITY = {
    "data": [
        {
            "from": "2026-12-17T12:30Z",
            "to": "2026-12-17T13:00Z",
            "intensity": {"forecast": 122, "actual": None, "index": "moderate"},
        },
        {
            "from": "2026-12-17T11:30Z",
            "to": "2026-12-17T12:00Z",
            "intensity": {"forecast": 124, "actual": 126, "index": "moderate"},
        },
        {
            "from": "2026-12-17T12:00Z",
            "to": "2026-12-17T12:30Z",
            "intensity": {"forecast": 122, "actual": None, "index": "moderate"},
        },
    ]
}


def test_fetch_grid_parses_both_endpoints(httpx_mock):
    httpx_mock.add_response(url=GENERATION_URL, json=GENERATION)
    httpx_mock.add_response(url=INTENSITY_URL, json=INTENSITY)

    grid = fetch_grid(NOW)

    assert grid.current_mix.start == datetime(2026, 12, 17, 12, 0, tzinfo=UTC)
    assert grid.current_mix.mix == {"wind": 46.8, "gas": 29.0, "coal": 0.0}
    assert [p.start.minute for p in grid.intensity] == [30, 0, 30]
    assert grid.current_intensity.value == 122
    assert grid.current_intensity.is_forecast
    assert grid.intensity[0].value == 126


def test_fetch_grid_identifies_itself(httpx_mock):
    httpx_mock.add_response(url=GENERATION_URL, json=GENERATION)
    httpx_mock.add_response(url=INTENSITY_URL, json=INTENSITY)

    fetch_grid(NOW)

    assert all(r.headers["User-Agent"].startswith("gbeng/") for r in httpx_mock.get_requests())


@pytest.mark.parametrize(
    "response",
    [
        {"status_code": 503},
        {"text": "<html>not json</html>"},
        {"json": {"data": []}},
        {"json": {"error": {"code": "400", "message": "Invalid date"}}},
        {"json": {"data": [{"from": "2026-12-17T12:00Z"}]}},
    ],
    ids=["http-error", "not-json", "empty", "error-body", "missing-field"],
)
def test_fetch_grid_raises_grid_error_on_bad_response(httpx_mock, response):
    httpx_mock.add_response(url=GENERATION_URL, **response)
    httpx_mock.add_response(url=INTENSITY_URL, json=INTENSITY, is_optional=True)

    with pytest.raises(GridError):
        fetch_grid(NOW)
