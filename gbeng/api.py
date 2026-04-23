import httpx

API_BASE = "https://api.carbonintensity.org.uk"


def fetch_generation() -> list[dict]:
    with httpx.Client(timeout=10) as client:
        response = client.get(f"{API_BASE}/generation")
        response.raise_for_status()
        return response.json()["data"]["generationmix"]


def fetch_intensity() -> dict:
    with httpx.Client(timeout=10) as client:
        response = client.get(f"{API_BASE}/intensity")
        response.raise_for_status()
        return response.json()["data"][0]["intensity"]
