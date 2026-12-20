import json
import os
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

ALBUM_URL = "https://open.spotify.com/album/6AORtDjduMM3bupSWzbTSG"  # evermore (deluxe)
DATA_FILE = "data.json"
WIB = timezone(timedelta(hours=7))

TRACK_TITLES = [
    "willow",
    "champagne problems",
    "gold rush",
    "‘tis the damn season",
    "tolerate it",
    "no body, no crime (feat. HAIM)",
    "happiness",
    "dorothea",
    "coney island (feat. The National)",
    "ivy",
    "cowboy like me",
    "long story short",
    "marjorie",
    "closure",
    "evermore (feat. Bon Iver)",
    "right where you left me",
    "it’s time to go",
]

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"album": "evermore (deluxe version)", "dates": [], "history": {}}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def scrape_spotify_totals(url):
    counts = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 1200})
        page.goto(url, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(4000)

        text = page.inner_text("main")
        browser.close()

    for line in text.splitlines():
        cleaned = line.strip().replace(",", "").replace(".", "")
        if cleaned.isdigit() and len(cleaned) >= 6:
            counts.append(int(cleaned))
    return counts

def main():
    data = load_data()
    today = datetime.now(WIB).strftime("%Y-%m-%d")

    prev_dates = [d for d in data["dates"] if d < today]
    prev_date = sorted(prev_dates)[-1] if prev_dates else None
    prev_map = (
        {t["title"]: t["total"] for t in data["history"][prev_date]["tracks"]}
        if prev_date
        else {}
    )

    fetched = scrape_spotify_totals(ALBUM_URL)
    tracks = []

    for idx, title in enumerate(TRACK_TITLES):
        new_total = fetched[idx] if idx < len(fetched) else prev_map.get(title, 0)
        prev_total = prev_map.get(title, 0)
        daily = (new_total - prev_total) if (prev_total > 0 and new_total >= prev_total) else 0

        tracks.append({
            "title": title,
            "total": new_total,
            "daily": daily,
        })

    if today not in data["dates"]:
        data["dates"].append(today)
    data["dates"] = sorted(data["dates"], reverse=True)

    data["history"][today] = {
        "updated_at": datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB"),
        "tracks": tracks,
    }

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

if __name__ == "__main__":
    main()
