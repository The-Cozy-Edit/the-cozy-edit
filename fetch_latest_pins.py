import base64
import json
import os
import requests

APP_ID = os.environ["PINTEREST_APP_ID"]
APP_SECRET = os.environ["PINTEREST_APP_SECRET"]
REFRESH_TOKEN = os.environ["PINTEREST_REFRESH_TOKEN"]
BASE_URL = "https://api.pinterest.com/v5"


def get_access_token() -> str:
    creds = base64.b64encode(f"{APP_ID}:{APP_SECRET}".encode()).decode()
    resp = requests.post(
        f"{BASE_URL}/oauth/token",
        headers={
            "Authorization": f"Basic {creds}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data={
            "grant_type": "refresh_token",
            "refresh_token": REFRESH_TOKEN,
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def fetch_latest_pins(limit: int = 4) -> list:
    token = get_access_token()
    resp = requests.get(
        f"{BASE_URL}/pins",
        headers={"Authorization": f"Bearer {token}"},
        params={"page_size": limit},
        timeout=30,
    )
    resp.raise_for_status()
    items = resp.json().get("items", [])

    cleaned = []
    for item in items[:limit]:
        images = item.get("media", {}).get("images", {})
        img_url = (
            images.get("600x", {}).get("url")
            or images.get("400x300", {}).get("url")
            or images.get("originals", {}).get("url")
            or ""
        )
        cleaned.append(
            {
                "id": item.get("id", ""),
                "title": item.get("title") or "The Cozy Edit Find",
                "description": (item.get("description") or "")[:120],
                "pin_url": f"https://www.pinterest.com/pin/{item.get('id')}/",
                "image_url": img_url,
            }
        )
    return cleaned


if __name__ == "__main__":
    pins = fetch_latest_pins(limit=4)
    with open("pins.json", "w", encoding="utf-8") as f:
        json.dump(pins, f, indent=2, ensure_ascii=False)
    print(f"Updated pins.json with {len(pins)} pins.")
