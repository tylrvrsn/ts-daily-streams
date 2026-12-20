import json
import os
import re
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

DATA_FILE = "data.json"
WIB = timezone(timedelta(hours=7))

SOURCES = {
    "evermore": "https://" + "open." + "spotify.com" + "/album/6AORtDjduMM3bupSWzbTSG",
    "fearless_og": "https://" + "open." + "spotify.com" + "/album/2gP2LMVcIFgVczSJqn340t",
    "fearless_tv": "https://" + "open." + "spotify.com" + "/album/4hDok0OAJd57SGIT8xuWJH",
    "twaf_og": "https://" + "open." + "spotify.com" + "/track/4pFvEWbjBpPUdYRQly0THs",
    "speak_now_dlx": "https://" + "open." + "spotify.com" + "/album/6S6JQWzUrJVcJLK4fi74Fw",
    "itwam_tv": "https://" + "open." + "spotify.com" + "/track/0kAZ3H6G9Zac4PMpmobMkj",
}

EVERMORE_TRACKS = [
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

# Each entry maps: (track_num, display_title, og_source_and_index, tv_source_and_index)
# Note: Fearless Platinum OG puts the 6 bonus tracks at indices 0..5 and standard 1..13 at indices 6..18
FEARLESS_MAP = [
    ("1", "Fearless", ("fearless_og", 6), ("fearless_tv", 0)),
    ("2", "Fifteen", ("fearless_og", 7), ("fearless_tv", 1)),
    ("3", "Love Story", ("fearless_og", 8), ("fearless_tv", 2)),
    ("4", "Hey Stephen", ("fearless_og", 9), ("fearless_tv", 3)),
    ("5", "White Horse", ("fearless_og", 10), ("fearless_tv", 4)),
    ("6", "You Belong With Me", ("fearless_og", 11), ("fearless_tv", 5)),
    ("7", "Breathe (feat. Colbie Caillat)", ("fearless_og", 12), ("fearless_tv", 6)),
    ("8", "Tell Me Why", ("fearless_og", 13), ("fearless_tv", 7)),
    ("9", "You’re Not Sorry", ("fearless_og", 14), ("fearless_tv", 8)),
    ("10", "The Way I Loved You", ("fearless_og", 15), ("fearless_tv", 9)),
    ("11", "Forever & Always", ("fearless_og", 16), ("fearless_tv", 10)),
    ("12", "The Best Day", ("fearless_og", 17), ("fearless_tv", 11)),
    ("13", "Change", ("fearless_og", 18), ("fearless_tv", 12)),
    ("14", "Jump Then Fall", ("fearless_og", 0), ("fearless_tv", 13)),
    ("15", "Untouchable", ("fearless_og", 1), ("fearless_tv", 14)),
    ("16", "Forever & Always (Piano Version)", ("fearless_og", 2), ("fearless_tv", 15)),
    ("17", "Come In With The Rain", ("fearless_og", 3), ("fearless_tv", 16)),
    ("18", "SuperStar", ("fearless_og", 4), ("fearless_tv", 17)),
    ("19", "The Other Side Of The Door", ("fearless_og", 5), ("fearless_tv", 18)),
    ("20", "Today Was A Fairytale", ("twaf_og", 0), ("fearless_tv", 19)),
    ("21", "You All Over Me (feat. Maren Morris) (From The Vault)", None, ("fearless_tv", 20)),
    ("22", "Mr. Perfectly Fine (From The Vault)", None, ("fearless_tv", 21)),
    ("23", "We Were Happy (From The Vault)", None, ("fearless_tv", 22)),
    ("24", "That’s When (feat. Keith Urban) (From The Vault)", None, ("fearless_tv", 23)),
    ("25", "Don’t You (From The Vault)", None, ("fearless_tv", 24)),
    ("26", "Bye Bye Baby (From The Vault)", None, ("fearless_tv", 25)),
    ("—", "If This Was A Movie", ("speak_now_dlx", 15), ("itwam_tv", 0)),
]

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"dates": [], "history": {}}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def scrape_counts(context, url, min_expected=1):
    captured_payloads = []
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
    page.close()

    for blob in captured_payloads + [html]:
        matches = re.findall(r'"playcount"\s*:\s*"?(\d+)"?', blob, flags=re.IGNORECASE)
        if len(matches) >= min_expected:
            return [int(m) for m in matches]

    vis_matches = re.findall(r'\b\d{1,3}(?:,\d{3}){2,3}\b', visible_text)
    if len(vis_matches) >= min_expected:
        return [int(m.replace(",", "")) for m in vis_matches]

    return []

def main():
    data = load_data()
    sp_dc = os.environ.get("SPOTIFY_SP_DC", "").strip()

    last_date = sorted(data["dates"])[-1] if data["dates"] else None
    last_tracks = data["history"][last_date]["tracks"] if last_date else []
    last_map = {(t.get("era", "evermore"), t["title"]): t for t in last_tracks}
    last_sum = sum(t["total"] for t in last_tracks)

    scraped = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 2600},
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

        for key, url in SOURCES.items():
            min_exp = 15 if key in ("evermore", "fearless_og", "fearless_tv", "speak_now_dlx") else 1
            scraped[key] = scrape_counts(context, url, min_exp)
            print(f"{key}: fetched {len(scraped[key])} counts")

        browser.close()

    all_tracks = []

    # 1. Build evermore tracks
    for idx, title in enumerate(EVERMORE_TRACKS):
        prev = last_map.get(("evermore", title), {})
        prev_total = prev.get("total", 0)
        new_total = scraped["evermore"][idx] if idx < len(scraped["evermore"]) else prev_total
        daily = (new_total - prev_total) if (prev_total > 0 and new_total >= prev_total) else 0
        all_tracks.append({
            "era": "evermore",
            "num": str(idx + 1),
            "title": title,
            "total": new_total,
            "daily": daily,
        })

    # 2. Build Fearless combined (OG + TV) tracks
    for num, title, og_ref, tv_ref in FEARLESS_MAP:
        prev = last_map.get(("Fearless", title), {})

        # OG calculation
        prev_og = prev.get("og_total", 0)
        if og_ref:
            src_key, src_idx = og_ref
            arr = scraped.get(src_key, [])
            og_total = arr[src_idx] if src_idx < len(arr) else prev_og
            og_daily = (og_total - prev_og) if (prev_og > 0 and og_total >= prev_og) else 0
        else:
            og_total = None
            og_daily = None

        # TV calculation
        prev_tv = prev.get("tv_total", 0)
        src_key, src_idx = tv_ref
        arr = scraped.get(src_key, [])
        tv_total = arr[src_idx] if src_idx < len(arr) else prev_tv
        tv_daily = (tv_total - prev_tv) if (prev_tv > 0 and tv_total >= prev_tv) else 0

        combined_total = (og_total or 0) + (tv_total or 0)
        combined_daily = (og_daily or 0) + (tv_daily or 0)

        entry = {
            "era": "Fearless",
            "num": num,
            "title": title,
            "total": combined_total,
            "daily": combined_daily,
            "tv_total": tv_total,
            "tv_daily": tv_daily,
        }
        if og_total is not None:
            entry["og_total"] = og_total
            entry["og_daily"] = og_daily

        all_tracks.append(entry)

    new_sum = sum(t["total"] for t in all_tracks)
    if new_sum == 0:
        print("No totals fetched; skipping.")
        return

    if last_date is None or new_sum > last_sum:
        label = datetime.now(WIB).strftime("%Y-%m-%d")
        if label in data["history"]:
            label = datetime.now(WIB).strftime("%Y-%m-%d (%H:%M)")

        data["dates"].append(label)
        data["dates"] = sorted(data["dates"], reverse=True)
        data["history"][label] = {
            "updated_at": datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB"),
            "tracks": all_tracks,
        }

        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"Saved update under {label}!")
    else:
        print("Spotify hasn't updated yet. Waiting for next check.")

if __name__ == "__main__":
    main()
