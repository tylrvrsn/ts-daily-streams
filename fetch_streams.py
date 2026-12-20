import json, os, re
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

DATA_FILE = "data.json"
WIB = timezone(timedelta(hours=7))
BASE = "https://" + "open." + "spotify.com"

SOURCES = {
    "fearless_og": f"{BASE}/album/2gP2LMVcIFgVczSJqn340t",
    "fearless_tv": f"{BASE}/album/4hDok0OAJd57SGIT8xuWJH",
    "twaf_og": f"{BASE}/track/4pFvEWbjBpPUdYRQly0THs",
    "speak_now_dlx": f"{BASE}/album/6S6JQWzUrJVcJLK4fi74Fw",
    "itwam_tv": f"{BASE}/track/0kAZ3H6G9Zac4PMpmobMkj",
    "evermore": f"{BASE}/album/6AORtDjduMM3bupSWzbTSG",
    "showgirl": f"{BASE}/album/4hF2gTGuPYlykYuphDxi8J",
}

CATALOG = [
    ("Fearless", "1", "Fearless", ("fearless_og", 6), ("fearless_tv", 0)),
    ("Fearless", "2", "Fifteen", ("fearless_og", 7), ("fearless_tv", 1)),
    ("Fearless", "3", "Love Story", ("fearless_og", 8), ("fearless_tv", 2)),
    ("Fearless", "4", "Hey Stephen", ("fearless_og", 9), ("fearless_tv", 3)),
    ("Fearless", "5", "White Horse", ("fearless_og", 10), ("fearless_tv", 4)),
    ("Fearless", "6", "You Belong With Me", ("fearless_og", 11), ("fearless_tv", 5)),
    ("Fearless", "7", "Breathe (feat. Colbie Caillat)", ("fearless_og", 12), ("fearless_tv", 6)),
    ("Fearless", "8", "Tell Me Why", ("fearless_og", 13), ("fearless_tv", 7)),
    ("Fearless", "9", "You’re Not Sorry", ("fearless_og", 14), ("fearless_tv", 8)),
    ("Fearless", "10", "The Way I Loved You", ("fearless_og", 15), ("fearless_tv", 9)),
    ("Fearless", "11", "Forever & Always", ("fearless_og", 16), ("fearless_tv", 10)),
    ("Fearless", "12", "The Best Day", ("fearless_og", 17), ("fearless_tv", 11)),
    ("Fearless", "13", "Change", ("fearless_og", 18), ("fearless_tv", 12)),
    ("Fearless", "14", "Jump Then Fall", ("fearless_og", 0), ("fearless_tv", 13)),
    ("Fearless", "15", "Untouchable", ("fearless_og", 1), ("fearless_tv", 14)),
    ("Fearless", "16", "Forever & Always (Piano Version)", ("fearless_og", 2), ("fearless_tv", 15)),
    ("Fearless", "17", "Come In With The Rain", ("fearless_og", 3), ("fearless_tv", 16)),
    ("Fearless", "18", "SuperStar", ("fearless_og", 4), ("fearless_tv", 17)),
    ("Fearless", "19", "The Other Side Of The Door", ("fearless_og", 5), ("fearless_tv", 18)),
    ("Fearless", "20", "Today Was A Fairytale", ("twaf_og", 0), ("fearless_tv", 19)),
    ("Fearless", "21", "You All Over Me (feat. Maren Morris) (From The Vault)", None, ("fearless_tv", 20)),
    ("Fearless", "22", "Mr. Perfectly Fine (From The Vault)", None, ("fearless_tv", 21)),
    ("Fearless", "23", "We Were Happy (From The Vault)", None, ("fearless_tv", 22)),
    ("Fearless", "24", "That’s When (feat. Keith Urban) (From The Vault)", None, ("fearless_tv", 23)),
    ("Fearless", "25", "Don’t You (From The Vault)", None, ("fearless_tv", 24)),
    ("Fearless", "26", "Bye Bye Baby (From The Vault)", None, ("fearless_tv", 25)),
    ("Fearless", "—", "If This Was A Movie", ("speak_now_dlx", 15), ("itwam_tv", 0)),
    ("evermore", "1", "willow", ("evermore", 0), None),
    ("evermore", "2", "champagne problems", ("evermore", 1), None),
    ("evermore", "3", "gold rush", ("evermore", 2), None),
    ("evermore", "4", "‘tis the damn season", ("evermore", 3), None),
    ("evermore", "5", "tolerate it", ("evermore", 4), None),
    ("evermore", "6", "no body, no crime (feat. HAIM)", ("evermore", 5), None),
    ("evermore", "7", "happiness", ("evermore", 6), None),
    ("evermore", "8", "dorothea", ("evermore", 7), None),
    ("evermore", "9", "coney island (feat. The National)", ("evermore", 8), None),
    ("evermore", "10", "ivy", ("evermore", 9), None),
    ("evermore", "11", "cowboy like me", ("evermore", 10), None),
    ("evermore", "12", "long story short", ("evermore", 11), None),
    ("evermore", "13", "marjorie", ("evermore", 12), None),
    ("evermore", "14", "closure", ("evermore", 13), None),
    ("evermore", "15", "evermore (feat. Bon Iver)", ("evermore", 14), None),
    ("evermore", "16", "right where you left me", ("evermore", 15), None),
    ("evermore", "17", "it’s time to go", ("evermore", 16), None),
    ("Showgirl", "1", "The Fate of Ophelia", ("showgirl", 0), None),
    ("Showgirl", "2", "Elizabeth Taylor", ("showgirl", 1), None),
    ("Showgirl", "3", "Opalite", ("showgirl", 2), None),
    ("Showgirl", "4", "Father Figure", ("showgirl", 3), None),
    ("Showgirl", "5", "Eldest Daughter", ("showgirl", 4), None),
    ("Showgirl", "6", "Ruin The Friendship", ("showgirl", 5), None),
    ("Showgirl", "7", "Actually Romantic", ("showgirl", 6), None),
    ("Showgirl", "8", "Wi$h Li$t", ("showgirl", 7), None),
    ("Showgirl", "9", "Wood", ("showgirl", 8), None),
    ("Showgirl", "10", "CANCELLED!", ("showgirl", 9), None),
    ("Showgirl", "11", "Honey", ("showgirl", 10), None),
    ("Showgirl", "12", "The Life of a Showgirl (feat. Sabrina Carpenter)", ("showgirl", 11), None),
    ("Showgirl", "13", "Patient Zero", ("showgirl", 12), None),
    ("Showgirl", "14", "Cleveland!", ("showgirl", 13), None),
    ("Showgirl", "15", "Pink Clouding", ("showgirl", 14), None),
    ("Showgirl", "16", "Babylon", ("showgirl", 15), None),
]

def scrape_counts(context, url, min_expected=1):
    payloads = []
    page = context.new_page()
    page.on("response", lambda r: payloads.append(r.text()) if ("pathfinder" in r.url or "spotify.com" in r.url) else None)
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(8000)
    html, text = page.content(), page.inner_text("body")
    page.close()

    for blob in payloads + [html]:
        m = re.findall(r'"playcount"\s*:\s*"?(\d+)"?', blob, flags=re.I)
        if len(m) >= min_expected:
            return [int(x) for x in m]
    vis = re.findall(r'\b\d{1,3}(?:,\d{3}){2,3}\b', text)
    return [int(x.replace(",", "")) for x in vis] if len(vis) >= min_expected else []

def main():
    data = json.load(open(DATA_FILE, encoding="utf-8")) if os.path.exists(DATA_FILE) else {"dates": [], "history": {}}
    today = datetime.now(WIB).strftime("%Y-%m-%d")

    prev_dates = [d for d in data["dates"] if d != today]
    base_date = sorted(prev_dates)[-1] if (today in data["history"] and prev_dates) else (sorted(data["dates"])[-1] if data["dates"] else None)
    base_tracks = data["history"][base_date]["tracks"] if base_date else []
    base_map = {(t.get("era", "evermore"), t["title"]): t for t in base_tracks}

    scraped = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 2600},
        )
        if sp_dc := os.environ.get("SPOTIFY_SP_DC", "").strip():
            ctx.add_cookies([{"name": "sp_dc", "value": sp_dc, "domain": ".spotify.com", "path": "/", "httpOnly": True, "secure": True}])
        for k, url in SOURCES.items():
            scraped[k] = scrape_counts(ctx, url, 15 if "/album/" in url else 1)
        browser.close()

    tracks = []
    for era, num, title, og_ref, tv_ref in CATALOG:
        prev = base_map.get((era, title), {})
        get_val = lambda ref, fallback: scraped[ref[0]][ref[1]] if (ref and ref[1] < len(scraped.get(ref[0], []))) else fallback

        prev_og = prev.get("og_total", prev.get("total", 0))
        og_tot = get_val(og_ref, prev_og) if og_ref else None
        og_day = (og_tot - prev_og) if (og_ref and prev_og > 0 and og_tot >= prev_og) else (0 if og_ref else None)

        prev_tv = prev.get("tv_total", 0)
        tv_tot = get_val(tv_ref, prev_tv) if tv_ref else None
        tv_day = (tv_tot - prev_tv) if (tv_ref and prev_tv > 0 and tv_tot >= prev_tv) else (0 if tv_ref else None)

        row = {"era": era, "num": num, "title": title, "total": (og_tot or 0) + (tv_tot or 0), "daily": (og_day or 0) + (tv_day or 0)}
        if tv_ref:
            row.update({"tv_total": tv_tot, "tv_daily": tv_day})
            if og_ref:
                row.update({"og_total": og_tot, "og_daily": og_day})
        tracks.append(row)

    new_sum = sum(t["total"] for t in tracks)
    latest_date = sorted(data["dates"])[-1] if data["dates"] else None
    latest_sum = sum(t["total"] for t in data["history"][latest_date]["tracks"]) if latest_date else 0

    if new_sum > 0 and (latest_date is None or new_sum > latest_sum):
        if today not in data["dates"]:
            data["dates"] = sorted(data["dates"] + [today], reverse=True)
        data["history"][today] = {"updated_at": datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB"), "tracks": tracks}
        json.dump(data, open(DATA_FILE, "w", encoding="utf-8"), indent=2)

if __name__ == "__main__":
    main()
