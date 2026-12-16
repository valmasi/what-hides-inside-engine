"""Step 4 (animated route): pictures for each beat, fetched onto the cloud runner only (animation/public/trend/,
git-ignored, gone when the job ends).

- photo beats: Wikimedia Commons search, licences PD / CC0 / CC BY only (no ShareAlike, NonCommercial or NoDerivs),
  then one Claude vision pass picks the candidate that shows the right thing and rejects faces of private people,
  logos/watermarks and anything graphic. Credits go into the video description.
- icon beats (and every rejected photo): Tabler outline icons (MIT), drawn on screen as blueprint line art.
"""
from __future__ import annotations

import base64
import json
import os
import re
import urllib.parse
from pathlib import Path

from . import llm
from .pick import ok_licence, strip_html
from .scan import _get

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "animation" / "public" / "trend"
TABLER = "https://cdn.jsdelivr.net/npm/@tabler/icons@3.59.0/icons/outline/{}.svg"


def icon_svg(name: str) -> tuple[str, str]:
    """(name actually used, inner SVG markup with pathLength=1 on every stroke element for the draw-on effect)."""
    for n in (name, re.sub(r"-\d+$", "", name), "point"):
        n = re.sub(r"[^a-z0-9\-]", "", (n or "").lower())
        if not n:
            continue
        try:
            svg = _get(TABLER.format(n), timeout=20).decode()
        except Exception:  # noqa: BLE001
            continue
        inner = svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")]
        inner = re.sub(r'<path stroke="none" d="M0 0h24v24H0z" fill="none"\s*/>', "", inner)
        inner = re.sub(r"<(path|line|circle|rect|polyline|polygon|ellipse)\b", r'<\1 pathLength="1"', inner)
        return n, inner.strip()
    raise RuntimeError("no icon available")


def commons_photos(query: str, n: int = 3) -> list[dict]:
    p = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
         "gsrnamespace": 6, "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280}
    import time
    for attempt in range(4):
        r = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
        if (r.get("error") or {}).get("code") != "cirrussearch-too-busy-error":
            break
        time.sleep(4 * (attempt + 1))  # Wikimedia's search is briefly overloaded: wait and retry
    if "error" in r or "query" not in r:
        print(f"  commons search returned no results block ({(r.get('error') or {}).get('code', 'empty')})")
    pages = r.get("query", {}).get("pages", {})
    out = []
    for pg in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value") or ""
        if not ok_licence(lic) or ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if (ii.get("width") or 0) < 800:
            continue
        out.append({"title": pg.get("title"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "licence": lic,
                    "artist": strip_html(meta.get("Artist", {}).get("value", "")) or "unknown author"})
        if len(out) >= n:
            break
    return out


VISION_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["choices"],
                 "properties": {"choices": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                     "required": ["beat", "candidate", "reason"],
                     "properties": {"beat": {"type": "integer"}, "candidate": {"type": "integer"}, "reason": {"type": "string"}}}}}}


def fetch(plan: dict) -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    beats = plan["beats"]
    cands: dict[int, list[dict]] = {}
    for i, b in enumerate(beats):
        if b["visual"]["kind"] == "photo" and b["visual"]["query"].strip():
            try:
                found = commons_photos(b["visual"]["query"], 2)
            except Exception as e:  # noqa: BLE001
                print(f"  photo search beat {i + 1} skipped ({type(e).__name__})")
                found = []
            for c in found:
                try:
                    c["data"] = _get(c["thumb"], timeout=40)
                except Exception as e:  # noqa: BLE001
                    print(f"  thumbnail fetch failed ({type(e).__name__} {getattr(e, 'code', '')})")
                    c["data"] = b""
            cands[i] = [c for c in found if c["data"]]
            print(f"  beat {i + 1}: {len(cands[i])} licensed photo candidates")
    chosen: dict[int, dict] = {}
    if any(cands.values()):
        content: list = []
        for i, cs in cands.items():
            for k, c in enumerate(cs):
                mt = "image/png" if c["thumb"].lower().endswith(".png") else "image/jpeg"
                content.append({"type": "text", "text": f"beat {i} candidate {k}: wanted '{beats[i]['visual']['query']}' "
                                f"for narration: {beats[i]['narration']}"})
                content.append({"type": "image", "source": {"type": "base64", "media_type": mt,
                                                            "data": base64.standard_b64encode(c["data"]).decode()}})
        content.append({"type": "text", "text": "For each beat pick the candidate that clearly shows what is wanted, or -1. "
                        "Reject: any recognisable face of a non-public person, children, logos or watermarks as the main "
                        "subject, gore or injury, text-heavy images, maps or charts that state facts the narration does "
                        "not, and anything misleading for the narration."})
        try:
            r = llm.ask("You are a careful picture editor for a factual documentary channel.", content, VISION_SCHEMA,
                        effort="low", max_tokens=4000, label="picture check")
            for ch in r.get("choices", []):
                bi, ci = int(ch["beat"]), int(ch["candidate"])
                if bi in cands and 0 <= ci < len(cands[bi]):
                    chosen[bi] = cands[bi][ci]
        except Exception as e:  # noqa: BLE001 - no picture check means no photos: line drawings are the safe fallback
            print(f"  picture check unavailable ({type(e).__name__}): using line drawings")
            if os.environ.get("TEST_PLAN"):  # test renders only (never uploaded): show the first licensed candidate
                chosen = {i: cs[0] for i, cs in cands.items() if cs}
    visuals = []
    for i, b in enumerate(beats):
        name, svg = icon_svg(b["visual"]["icon"])
        if i in chosen:
            c = chosen[i]
            ext = ".png" if c["thumb"].lower().endswith(".png") else ".jpg"
            (OUT / f"b{i + 1}{ext}").write_bytes(c["data"])
            visuals.append({"kind": "photo", "src": f"trend/b{i + 1}{ext}", "icon": svg,
                            "credit": f"{c['title'].removeprefix('File:')}: {c['artist']}, {c['licence']}, via Wikimedia Commons ({c['page']})"})
        else:
            visuals.append({"kind": "icon", "icon": svg, "icon_name": name})
    print(f"  pictures: {sum(v['kind'] == 'photo' for v in visuals)} photos, {sum(v['kind'] == 'icon' for v in visuals)} line drawings")
    return visuals
