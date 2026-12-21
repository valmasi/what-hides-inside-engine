"""Step 2: choose what to post, and how.

Owner rule (2026-12-15): if the top video "is not for a creator", re-share it; if it belongs to a creator, make an
animated version in the dossier format. In law almost every video has an owner (a phone clip belongs to whoever filmed
it), so "not for a creator" is read as: footage whose owner has released it for reuse AND that can be fetched through
an official download. That is (a) NASA video (US federal work, public domain, official API) and (b) Wikimedia Commons
video under PD / CC0 / CC BY. YouTube Creative Commons videos are not downloaded: YouTube's terms forbid downloading
and it blocks cloud runners. Everything else becomes an animated version: an ORIGINAL explainer on the same story,
written from independent sources (never the creator's script, footage, characters or likeness).

Safety: some trends must not become a quick automated video at all (tragedies, violence, elections, accusations
about real people, minors, sexual content, medical advice). Those are skipped and the next candidate is used.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import urllib.parse

from . import llm
from .scan import _get

PICK_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["ranked"],
    "properties": {"ranked": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["ref", "views", "topic", "why_trending", "angle", "owner_type", "safe", "skip_reason", "public_domain_query", "subjects"],
        "properties": {
            "ref": {"type": "string"}, "views": {"type": "integer"}, "topic": {"type": "string"},
            "why_trending": {"type": "string"}, "angle": {"type": "string"},
            "owner_type": {"type": "string", "enum": ["creator", "news_outlet", "brand", "public_body", "private_individual", "unknown"]},
            "safe": {"type": "boolean"}, "skip_reason": {"type": "string"},
            "public_domain_query": {"type": "string"},
            "subjects": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["subject", "query"],
                                                    "properties": {"subject": {"type": "string"}, "query": {"type": "string"}}}}}}}},
}

RULES = """Safety rules (any one means safe=false, with skip_reason):
- deaths, injuries, disasters or attacks in the last 7 days; graphic or violent content; suicide or self-harm
- elections, campaigns, party politics, or a contested political claim
- accusations, crimes, court cases or rumours about named real people; anything about a private individual
- children as the subject; sexual content; hate; gambling; drugs; medical, legal or financial advice
- a video whose value is the creator's own creative work (film/TV/game trailers, music videos, ads and brand promos,
  comedy skits, bloopers, pranks, dances, personal vlogs) UNLESS it shows a real-world thing with a factual mechanism,
  science or history angle that stands on its own (e.g. a viral cooking video -> the food science of that technique;
  a stunt -> the physics). Then the Short is about that real-world thing, never a retelling of the video, its plot,
  its people or its jokes. If no such angle exists, safe=false.
Allowed and welcome: science, technology, engineering, space, nature, history, how things work, sport facts,
consumer products, records, military technology and history explained factually without gore, viral phenomena
with a real mechanism behind them."""


def _traffic(t: str) -> int:
    """'2000+' / '50K+' / '1M+' -> number (Google Trends approximate searches)."""
    m = re.match(r"([\d.,]+)\s*([KM]?)", (t or "").replace(",", ""), re.I)
    if not m:
        return 0
    n = float(m.group(1))
    return int(n * {"K": 1e3, "M": 1e6}.get(m.group(2).upper(), 1))


def choose(scan: dict, covered: list[str], now: dt.datetime, extra: str = "") -> list[dict]:
    """Owner 2026-12-17 ("Yes, widen it"): today's most-viewed videos stay the first choice, and today's top Google
    searches (with the news stories behind them) are candidates too. The run then orders the safe ones by how many
    free, verifiable photos exist for their real subjects."""
    pool = []
    for i, v in enumerate(scan.get("youtube", [])[:20]):
        pool.append({"ref": f"youtube:{i}", "kind": "most-viewed video",
                     **{k: v.get(k) for k in ("title", "creator", "views", "age_hours", "licence", "description")}})
    for i, v in enumerate(scan.get("social", [])):
        pool.append({"ref": f"social:{i}", "kind": "viral social video",
                     **{k: v.get(k) for k in ("platform", "title", "creator", "views", "views_source", "story")}})
    seen = set()
    for i, t in enumerate(scan.get("google_trends", [])[:30]):
        q = (t.get("query") or "").strip().lower()
        if not q or q in seen:
            continue
        seen.add(q)
        pool.append({"ref": f"trend:{i}", "kind": "top Google search today", "title": t["query"], "geo": t.get("geo"),
                     "views": _traffic(t.get("traffic", "")), "views_source": f"Google Trends approx. searches {t.get('traffic')}",
                     "news": [n.get("title") for n in (t.get("news") or []) if n.get("title")][:2]})
    system = ("You are the editor of an animated explainer Shorts channel. You pick today's trending stories to cover. "
              "You follow the safety rules exactly.\n" + RULES)
    prompt = (f"Today is {now:%d %B %Y}. Candidates: today's most-viewed videos, viral social videos, and today's top Google "
              f"searches with the news behind them:\n{json.dumps(pool, ensure_ascii=False)}\n\n"
              f"Topics this channel covered or already tried today (do not repeat): {json.dumps(covered, ensure_ascii=False)}\n\n"
              "Judge each candidate and return the best 10. Most-viewed videos come first when they make a strong, safe, "
              "factual explainer; top searches and news stories are equally welcome when they do. For every item give: "
              "views (copy the candidate's number), the underlying story (topic), why it is trending, an explainer angle for "
              "a 35-45 second dark 'dossier' style animated Short (a timeline of how this came to be, or the hidden mechanism "
              "behind it; about the real-world thing, not the video itself), who owns the video (owner_type; 'news_outlet' "
              "for a search/news story), safe true/false with skip_reason (free photos of the actual subject are required, so "
              "prefer stories about famous, widely photographed real things: machines, places, buildings, animals, space, "
              "vehicles, everyday objects; an obscure prototype, a private event or a person-centred story is a poor pick), "
              "STRONGLY prefer a question whose answer can be SEEN in ordinary photographs (a shape, a colour, a material, a "
              "place, a before and after, an object people use). Avoid questions whose answer is hidden or invisible (inside "
              "a machine, inside a body, waves, chemistry, tactics): there is no footage or custom animation to show them; "
              "public_domain_query: a short query for NASA's video library or Wikimedia Commons ONLY if the video itself is, "
              "or clearly re-posts, official NASA or other public-domain footage (else an empty string), and subjects: 5-8 "
              "concrete, widely photographed real things at the heart of the explainer, each with a 1-3 word search query "
              "(e.g. subject 'Jurassic World VelociCoaster', query 'VelociCoaster').")
    r = llm.ask(system, prompt + extra, PICK_SCHEMA, effort="low", max_tokens=14000, label="pick", model=llm.SMALL)
    ranked = [x for x in r.get("ranked", []) if x.get("safe")]
    ranked.sort(key=lambda x: (0 if x.get("ref", "").startswith(("youtube", "social")) else 1, -int(x.get("views") or 0)))
    return ranked


def photo_score(item: dict) -> int:
    """How many of the story's real subjects have at least 2 free, licensed photos (search only, no downloads)."""
    from .assets import commons, openverse
    from concurrent.futures import ThreadPoolExecutor

    def one(sub):
        q = " ".join((sub.get("query") or sub.get("subject") or "").split()[:4])
        n = 0
        for fn in (commons, openverse):
            try:
                n += len(fn(q, 3))
            except Exception:  # noqa: BLE001
                pass
            if n >= 2:
                break
        return n >= 2
    subs = (item.get("subjects") or [])[:6]
    with ThreadPoolExecutor(max_workers=3) as ex:  # a few at a time: Commons refuses floods
        return sum(ex.map(one, subs))


def _nasa(q: str, now: dt.datetime) -> list[dict]:
    url = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": q, "media_type": "video", "year_start": now.year - 1})
    items = json.loads(_get(url)).get("collection", {}).get("items", [])[:10]
    out = []
    for it in items:
        d = (it.get("data") or [{}])[0]
        created = d.get("date_created", "")[:10]
        try:
            age = (now.date() - dt.date.fromisoformat(created)).days
        except ValueError:
            continue
        if age <= 14:
            out.append({"source": "nasa", "id": d.get("nasa_id"), "title": d.get("title"), "date": created,
                        "center": d.get("center"), "page": f"https://images.nasa.gov/details/{d.get('nasa_id')}",
                        "licence": "NASA media, public domain (US federal work); no NASA endorsement implied"})
    return out


def _commons(q: str) -> list[dict]:
    p = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:video", "gsrnamespace": 6,
         "gsrlimit": 10, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime"}
    pages = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p))).get("query", {}).get("pages", {})
    out = []
    for pg in pages.values():
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = (meta.get("LicenseShortName", {}).get("value") or "").lower()
        if not ok_licence(lic):
            continue
        out.append({"source": "commons", "id": pg.get("title"), "title": pg.get("title"), "url": ii.get("url"),
                    "page": ii.get("descriptionurl"), "licence": meta.get("LicenseShortName", {}).get("value"),
                    "artist": strip_html(meta.get("Artist", {}).get("value", "")), "bytes": ii.get("size", 0)})
    return out


def ok_licence(lic: str) -> bool:
    lic = lic.lower().replace(" ", "-")
    if "sa" in lic.split("-") or "nc" in lic.split("-") or "nd" in lic.split("-"):
        return False
    return lic.startswith(("public-domain", "pd", "cc0", "cc-by-")) or lic in ("cc-by", "public domain")


def strip_html(s: str) -> str:
    import re
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()[:120]


MATCH_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["index", "why"],
                "properties": {"index": {"type": "integer"}, "why": {"type": "string"}}}


def public_domain_source(item: dict, now: dt.datetime) -> dict | None:
    """Official public-domain / open-licence footage of the same event, if any."""
    q = (item.get("public_domain_query") or "").strip()
    if not q:
        return None
    found = []
    for fn in (lambda: _nasa(q, now), lambda: _commons(q)):
        try:
            found += fn()
        except Exception as e:  # noqa: BLE001
            print(f"  public-domain search skipped ({type(e).__name__})")
    if not found:
        return None
    r = llm.ask("You match news stories to official footage. Answer -1 unless a video clearly shows the same event.",
                f"Story: {item['topic']}\nCandidate official videos: {json.dumps(found, ensure_ascii=False)}\n"
                "Which index shows the same event as the story? -1 if none.", MATCH_SCHEMA, effort="low",
                max_tokens=2000, label="public-domain match", model=llm.SMALL)
    i = int(r.get("index", -1))
    return found[i] if 0 <= i < len(found) else None
