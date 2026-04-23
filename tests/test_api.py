import httpx
import pytest

from gbeng.api import fetch_generation, fetch_intensity

GENERATION_RESPONSE = {
    "data": {
        "generationmix": [
            {"fuel": "wind", "perc": 35.2},
            {"fuel": "gas", "perc": 28.1},
            {"fuel": "nuclear", "perc": 20.0},
            {"fuel": "solar", "perc": 8.5},
            {"fuel": "imports", "perc": 5.0},
            {"fuel": "hydro", "perc": 2.1},
            {"fuel": "biomass", "perc": 1.1},
        ]
    }
}

INTENSITY_RESPONSE = {
    "data": [
        {
            "intensity": {
                "actual": 142,
                "forecast": 150,
                "index": "moderate",
            }
        }
    ]
}


def test_fetch_generation_returns_mix(httpx_mock):
    httpx_mock.add_response(
        url="https://api.carbonintensity.org.uk/generation",
        json=GENERATION_RESPONSE,
    )
    result = fetch_generation()
    assert len(result) == 7
    assert result[0] == {"fuel": "wind", "perc": 35.2}


def test_fetch_generation_raises_on_http_error(httpx_mock):
    httpx_mock.add_response(
        url="https://api.carbonintensity.org.uk/generation",
        status_code=503,
    )
    with pytest.raises(httpx.HTTPStatusError):
        fetch_generation()


def test_fetch_intensity_returns_intensity(httpx_mock):
    httpx_mock.add_response(
        url="https://api.carbonintensity.org.uk/intensity",
        json=INTENSITY_RESPONSE,
    )
    result = fetch_intensity()
    assert result == {"actual": 142, "forecast": 150, "index": "moderate"}


def test_fetch_intensity_raises_on_http_error(httpx_mock):
    httpx_mock.add_response(
        url="https://api.carbonintensity.org.uk/intensity",
        status_code=500,
    )
    with pytest.raises(httpx.HTTPStatusError):
        fetch_intensity()
