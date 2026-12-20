import json
import os
import re
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

ALBUM_URL = "https://" + "open." + "spotify.com" + "/album/6AORtDjduMM3bupSWzbTSG"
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
    sp_dc = os.environ.get("SPOTIFY_SP_DC", "").strip()
    captured_payloads = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 1800},
        )
        if sp_dc:
            context.add_cookies([{
                "name": "sp_dc",
                "value": sp_dc,
                "domain": ".spotify.com",
                "path": "/",
                "httpOnly": True,
                "secure": True,
            }])

        page = context.new_page()

        def handle_response(response):
            if "pathfinder" in response.url or "spotify.com" in response.url:
                try:
                    captured_payloads.append(response.text())
                except Exception:
                    pass

        page.on("response", handle_response)
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(8000)
        html = page.content()
        visible_text = page.inner_text("body")
        browser.close()

    for blob in captured_payloads + [html]:
        matches = re.findall(r'"playcount"\s*:\s*"?(\d+)"?', blob, flags=re.IGNORECASE)
        if len(matches) >= 15:
            return [int(m) for m in matches[:len(TRACK_TITLES)]]

    vis_matches = re.findall(r'\b\d{1,3}(?:,\d{3}){2,3}\b', visible_text)
    if len(vis_matches) >= 15:
        return [int(m.replace(",", "")) for m in vis_matches[:len(TRACK_TITLES)]]

    return []

def main():
    data = load_data()
    fetched = scrape_spotify_totals(ALBUM_URL)
    if not fetched:
        print("No playcounts fetched; skipping.")
        return

    # Compare against the most recent saved snapshot regardless of clock time
    last_date = sorted(data["dates"])[-1] if data["dates"] else None
    last_tracks = data["history"][last_date]["tracks"] if last_date else []
    last_map = {t["title"]: t["total"] for t in last_tracks}
    last_sum = sum(t["total"] for t in last_tracks)

    tracks = []
    for idx, title in enumerate(TRACK_TITLES):
        new_total = fetched[idx] if idx < len(fetched) else last_map.get(title, 0)
        prev_total = last_map.get(title, 0)
        daily = (new_total - prev_total) if (prev_total > 0 and new_total >= prev_total) else 0
        tracks.append({"title": title, "total": new_total, "daily": daily})

    new_sum = sum(t["total"] for t in tracks)

    # Only save a new entry if this is Day 1 OR Spotify's numbers actually increased
    if last_date is None or new_sum > last_sum:
        label = datetime.now(WIB).strftime("%Y-%m-%d")
        # If Spotify updated twice on the same calendar date, keep unique label
        if label in data["history"]:
            label = datetime.now(WIB).strftime("%Y-%m-%d (%H:%M)")

        data["dates"].append(label)
        data["dates"] = sorted(data["dates"], reverse=True)
        data["history"][label] = {
            "updated_at": datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB"),
            "tracks": tracks,
        }

        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"Saved new update under {label}!")
    else:
        print("Spotify hasn't updated yet (totals unchanged). Waiting for next check.")

if __name__ == "__main__":
    main()
