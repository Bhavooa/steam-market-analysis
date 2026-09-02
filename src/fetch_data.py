"""Pull raw data for Module 1 (genre saturation vs. revenue decay) from
SteamSpy and the Steam Store API. Writes untouched JSON to data/raw/.
"""

import json
import time
from pathlib import Path

import requests

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

STEAMSPY_URL = "https://steamspy.com/api.php"
STORE_APPDETAILS_URL = "https://store.steampowered.com/api/appdetails"


def fetch_steamspy_page(page: int) -> dict:
    """One page (~1000 apps) of SteamSpy's 'all' request: owners estimate,
    genre, price, review counts, etc."""
    resp = requests.get(STEAMSPY_URL, params={"request": "all", "page": page})
    resp.raise_for_status()
    return resp.json()


def fetch_app_details(appid: int) -> dict:
    """Store API detail for one app: precise genres/categories, release
    date, current price. Keyless, but rate-limited (~1 req/sec is safe).
    Forces English so genre labels are consistent (the API otherwise
    localizes by requester IP/region)."""
    resp = requests.get(
        STORE_APPDETAILS_URL, params={"appids": appid, "l": "english"}
    )
    resp.raise_for_status()
    return resp.json()


def fetch_steamspy_appdetails(appid: int) -> dict:
    """Per-app SteamSpy request. Unlike the bulk 'all' page, this includes
    real average_forever/average_2weeks playtime (bulk pages zero these
    out)."""
    resp = requests.get(
        STEAMSPY_URL, params={"request": "appdetails", "appid": appid}
    )
    resp.raise_for_status()
    return resp.json()


def fetch_playtime_for_apps(appids: list[int], delay: float = 1.0) -> dict:
    """Per-app SteamSpy playtime for each appid, one request at a time.
    Apps that fail are skipped, not fatal."""
    results = {}
    for appid in appids:
        try:
            results[appid] = fetch_steamspy_appdetails(appid)
        except requests.RequestException as exc:
            print(f"skip {appid}: {exc}")
        time.sleep(delay)
    return results


def fetch_genres_for_apps(appids: list[int], delay: float = 1.0) -> dict:
    """Store API detail for each appid, one request at a time (keyless but
    rate-limited — ~1 req/sec is safe). Apps that fail are skipped, not
    fatal, so one bad appid doesn't kill a long-running batch."""
    results = {}
    for appid in appids:
        try:
            results[appid] = fetch_app_details(appid)
        except requests.RequestException as exc:
            print(f"skip {appid}: {exc}")
        time.sleep(delay)
    return results


def save_raw(data: dict, filename: str) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / filename
    path.write_text(json.dumps(data))
    return path


if __name__ == "__main__":
    page = fetch_steamspy_page(0)
    out = save_raw(page, "steamspy_page0.json")
    print(f"saved {len(page)} apps to {out}")
