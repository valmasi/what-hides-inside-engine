"""Step 1: find the most-viewed videos of the last 24 hours.

- YouTube: official Data API v3 (exact view counts): search.list ordered by views, published in the last 24 h, for the
  configured regions, plus the regional "most popular" charts; then videos.list for statistics and licence.
- TikTok, Instagram, X: none of them offers an API for "most viewed in the last 24 hours" (X's is paid, TikTok's is
  for academics only), and scraping them breaks their terms. So the best *public* signal is used instead: Claude
  searches the web (news reports, trend trackers, the platforms' own public trend pages) and returns the viral videos
  it can source, with the reported view counts and links. Each item keeps its source link.
- Google Trends "trending now" RSS (UK + US) adds what people are searching for.
Nothing is downloaded here; only titles, links and numbers.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from . import llm

UA = {"User-Agent": "what-hides-inside-engine/1.0 (+github.com/valmasi/what-hides-inside-engine)"}
YT = "https://www.googleapis.com/youtube/v3/"


def _get(url: str, headers: dict | None = None, timeout=30, retries: int = 4) -> bytes:
    import time
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt >= retries - 1:
                raise
            time.sleep(3 * 2 ** attempt)  # polite back-off (Wikimedia rate limits)
    raise RuntimeError("unreachable")


def yt_token() -> str:
    data = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
        return json.load(r)["access_token"]


def _yt(path: str, params: dict, tok: str) -> dict:
    return json.loads(_get(YT + path + "?" + urllib.parse.urlencode(params), {"Authorization": "Bearer " + tok}))


def _iso_dur(s: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def youtube(regions: list[str], now: dt.datetime) -> list[dict]:
    tok = yt_token()
    since = (now - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids: list[str] = []
    for rg in regions:
        r = _yt("search", {"part": "id", "type": "video", "order": "viewCount", "publishedAfter": since,
                           "regionCode": rg, "maxResults": 25, "safeSearch": "strict"}, tok)
        ids += [i["id"]["videoId"] for i in r.get("items", []) if i.get("id", {}).get("videoId")]
        r = _yt("videos", {"part": "id", "chart": "mostPopular", "regionCode": rg, "maxResults": 25}, tok)
        ids += [i["id"] for i in r.get("items", [])]
    ids = list(dict.fromkeys(ids))
    out = []
    for k in range(0, len(ids), 50):
        r = _yt("videos", {"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids[k:k + 50])}, tok)
        for v in r.get("items", []):
            pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            age_h = (now - pub).total_seconds() / 3600
            if age_h > 26:  # the charts can hold older videos; keep the last ~24 h only
                continue
            out.append({
                "platform": "youtube", "id": v["id"], "url": f"https://www.youtube.com/watch?v={v['id']}",
                "title": v["snippet"]["title"], "creator": v["snippet"]["channelTitle"],
                "views": int(v.get("statistics", {}).get("viewCount", 0)), "views_source": "YouTube Data API",
                "published": v["snippet"]["publishedAt"], "age_hours": round(age_h, 1),
                "seconds": _iso_dur(v.get("contentDetails", {}).get("duration", "")),
                "licence": v.get("status", {}).get("license", "youtube"),
                "category": v["snippet"].get("categoryId"), "description": v["snippet"].get("description", "")[:300],
            })
    out.sort(key=lambda x: -x["views"])
    return out[:20]


def google_trends(geos: list[str]) -> list[dict]:
    out = []
    ns = {"ht": "https://trends.google.com/trending/rss"}
    for g in geos:
        try:
            root = ET.fromstring(_get(f"https://trends.google.com/trending/rss?geo={g}"))
        except Exception as e:  # noqa: BLE001 - optional signal
            print(f"  google trends {g}: skipped ({type(e).__name__})")
            continue
        for it in root.iter("item"):
            news = [{"title": (n.findtext("ht:news_item_title", "", ns) or "").strip(),
                     "url": n.findtext("ht:news_item_url", "", ns), "source": n.findtext("ht:news_item_source", "", ns)}
                    for n in it.findall("ht:news_item", ns)][:2]
            out.append({"geo": g, "query": it.findtext("title", ""), "traffic": it.findtext("ht:approx_traffic", "", ns),
                        "news": news})
    return out[:40]


SOCIAL_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["items"],
    "properties": {"items": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["platform", "what", "creator", "views", "views_note", "posted", "url", "evidence_url", "story"],
        "properties": {
            "platform": {"type": "string", "enum": ["tiktok", "instagram", "x"]},
            "what": {"type": "string"}, "creator": {"type": "string"},
            "views": {"type": "integer"}, "views_note": {"type": "string"},
            "posted": {"type": "string"}, "url": {"type": "string"}, "evidence_url": {"type": "string"},
            "story": {"type": "string"}}}}},
}


def social(now: dt.datetime) -> list[dict]:
    day = now.strftime("%A %d %B %Y")
    system = ("You are a careful social-media trend researcher. You report only what public sources show, with links. "
              "Never invent view counts: give the number a source reports (0 if none) and say where it comes from.")
    prompt = (f"Today is {day} ({now:%H:%M} UTC). Find the most-viewed / most viral individual videos posted on TikTok, "
              "Instagram (Reels) and X in roughly the last 24 hours (48 at most). Use news coverage, trend trackers and the "
              "platforms' public trend pages. Up to 4 per platform, most-viewed first. For each: what the video shows, the "
              "posting account (a public figure, brand, news outlet, or 'private individual'), reported views with the "
              "source, when it was posted, the video's own URL if a source gives it (else empty), the URL of the page that "
              "reports it (evidence_url), and the underlying story or topic in one sentence. Skip anything you cannot "
              "date to the last 48 hours.")
    try:
        r = llm.ask(system, prompt, SOCIAL_SCHEMA, search=5, effort="low", max_tokens=12000, label="social scan")
    except (llm.BudgetExceeded, llm.Refused, ValueError) as e:
        print(f"  social scan skipped: {e}")
        return []
    items = r.get("items", [])
    for i in items:
        i["views_source"] = i.pop("views_note", "")
        i["title"] = i.pop("what")
        i["licence"] = "unknown (platform terms: owned by the uploader)"
    return items


def run(cfg: dict, now: dt.datetime) -> dict:
    res = {"scanned_utc": now.strftime("%Y-%m-%dT%H:%MZ"), "youtube": [], "social": [], "google_trends": []}
    try:
        res["youtube"] = youtube(cfg.get("regions", ["US", "GB"]), now)
        print(f"  youtube: {len(res['youtube'])} videos from the last 24 h")
    except Exception as e:  # noqa: BLE001
        print(f"  youtube scan failed: {type(e).__name__}")
        res["youtube_error"] = f"{type(e).__name__}: {str(e)[:200]}"
    res["google_trends"] = google_trends(cfg.get("regions", ["US", "GB"]))
    # paid web search that rarely gave a usable topic: off unless trend.social_scan is set (owner 2026-12-21, cheaper)
    res["social"] = social(now) if cfg.get("social_scan") else []
    print(f"  social: {len(res['social'])} items; google trends: {len(res['google_trends'])}")
    return res
