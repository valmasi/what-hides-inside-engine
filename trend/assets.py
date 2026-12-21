"""Step 4 (animated route): a REAL picture of the actual thing for every beat (owner rule, 2026-12-16: "the schemes/
drawings MUST show the actual thing that we are talking about, not just a similar reference").

- Each beat names its exact subject (e.g. "Jurassic World VelociCoaster, Universal Islands of Adventure").
- Candidates come from Wikimedia Commons and Openverse (Flickr, museums, libraries), licences PD / CC0 / CC BY only.
- Claude looks at every candidate WITH its title/description and accepts it only if it shows that exact subject
  (a different coaster, a look-alike, a modern photo for a historic event = rejected), and no private person's face,
  gore, logo-as-subject or watermark.
- A beat about the same subject may reuse another beat's verified picture. "trace" beats show a verified photo as a
  technical line drawing. Generic icons are never used as a beat's picture.
- Beats with no verified picture are listed in NoAccuratePicture: the caller drops them (if the hook still has its
  picture and at least 6 beats remain) or skips the topic. Files live only on the runner (animation/public/trend/).
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import time
import urllib.error
import urllib.parse
from pathlib import Path

from . import llm
from .pick import ok_licence, strip_html
from .scan import _get

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "animation" / "public" / "trend"


class NoAccuratePicture(RuntimeError):
    def __init__(self, missing: list[int], visuals: list):
        super().__init__(f"no verified picture for beats {[m + 1 for m in missing]}")
        self.missing, self.visuals = missing, visuals


_SEARCHES: dict = {}  # (site, query, n) -> results: ranking and the library ask the same questions; ask once


def _memo(site):
    def wrap(fn):
        def inner(query: str, n: int = 4) -> list[dict]:
            k = (site, query.strip().lower(), n)
            if k not in _SEARCHES:
                _SEARCHES[k] = fn(query, n)
            return [dict(x) for x in _SEARCHES[k]]
        return inner
    return wrap


@_memo("commons")
def commons(query: str, n: int = 4) -> list[dict]:
    p = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
         "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280}
    for attempt in range(4):
        r = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
        if (r.get("error") or {}).get("code") != "cirrussearch-too-busy-error":
            break
        time.sleep(4 * (attempt + 1))  # Wikimedia's search is briefly overloaded: wait and retry
    out = []
    for pg in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99)):
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value") or ""
        if not ok_licence(lic) or ii.get("mime") not in ("image/jpeg", "image/png") or (ii.get("width") or 0) < 450:
            continue
        out.append({"title": pg.get("title", "").removeprefix("File:"), "desc": strip_html(meta.get("ImageDescription", {}).get("value", ""))[:200],
                    "url": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl"), "licence": lic,
                    "artist": strip_html(meta.get("Artist", {}).get("value", "")) or "unknown author", "via": "Wikimedia Commons"})
        if len(out) >= n:
            break
    return out


_OPENVERSE = {"off": False}


@_memo("openverse")
def openverse(query: str, n: int = 4) -> list[dict]:
    """Openverse limits anonymous searches; after its first refusal the run uses Wikimedia Commons only."""
    if _OPENVERSE["off"]:
        return []
    q = {"q": query, "license": "by,cc0,pdm", "page_size": 10, "mature": "false"}
    try:
        r = json.loads(_get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(q), retries=1))
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            _OPENVERSE["off"] = True
            print(f"  openverse: refused ({e.code}); Wikimedia Commons only for the rest of this run")
            return []
        raise
    out = []
    for it in r.get("results", []):
        if (it.get("width") or 0) < 450:
            continue
        lic = f"{'CC BY' if it['license'] == 'by' else it['license'].upper()} {it.get('license_version', '')}".strip()
        out.append({"title": it.get("title") or "", "desc": ", ".join(t.get("name", "") for t in (it.get("tags") or [])[:8]),
                    "url": it.get("url"), "page": it.get("foreign_landing_url"), "licence": lic,
                    "artist": it.get("creator") or "unknown author", "via": it.get("source", "Openverse")})
        if len(out) >= n:
            break
    return out


def prepare(url: str, dest: Path, crop: list | None = None) -> bytes:
    """Download one picture onto the runner, optionally crop (fractions x0,y0,x1,y1), save as a <=1400 px JPEG."""
    from PIL import Image

    im = Image.open(io.BytesIO(_get(url, timeout=60))).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    im.thumbnail((1400, 1400))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=86)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(buf.getvalue())
    return buf.getvalue()


VERIFY_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["choices"],
                 "properties": {"choices": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                     "required": ["beat", "candidate", "exact_subject", "reason"],
                     "properties": {"beat": {"type": "integer"}, "candidate": {"type": "integer"},
                                    "exact_subject": {"type": "boolean"}, "reason": {"type": "string"}}}}}}


def fetch(plan: dict) -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    beats = plan["beats"]
    cands: dict[int, list[dict]] = {}
    seen: dict[str, list[dict]] = {}
    for i, b in enumerate(beats):
        v = b["visual"]
        if v.get("type") == "PHYSICS_DIAGRAM":
            continue
        key = v["subject"].strip().lower()
        if key in seen:
            cands[i] = seen[key]
            continue
        found: list[dict] = []
        qs = [" ".join(q.split()[:4]) for q in (v.get("queries") or [])[:3]]  # short searches find far more
        for q in list(dict.fromkeys(qs)):
            for fn in (commons, openverse):
                try:
                    found += fn(q)
                except Exception as e:  # noqa: BLE001
                    print(f"  picture search ({fn.__name__}) failed: {type(e).__name__}")
        uniq = list({c["url"]: c for c in found if c.get("url")}.values())[:5]
        for c in uniq:
            try:
                c["data"] = prepare(c["url"], OUT / "_cand" / f"{abs(hash(c['url']))}.jpg")
            except Exception as e:  # noqa: BLE001
                print(f"  picture download failed ({type(e).__name__})")
                c["data"] = b""
        cands[i] = seen[key] = [c for c in uniq if c["data"]][:4]
        print(f"  beat {i + 1}: {len(cands[i])} licensed candidates for '{v['subject'][:50]}'")
    chosen: dict[int, dict] = {}
    asked = {i: cs for i, cs in cands.items() if cs}
    if asked:
        content: list = [{"type": "text", "text": "You check that each beat's picture shows EXACTLY the named subject."}]
        for i, cs in asked.items():
            for k, c in enumerate(cs):
                content.append({"type": "text", "text": f"beat_id {i}, candidate {k}. Subject wanted: {beats[i]['visual']['subject']}. "
                                f"Narration: {beats[i]['narration']}. File title: {c['title']}. Description: {c['desc']}"})
                content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                            "data": base64.standard_b64encode(c["data"]).decode()}})
        content.append({"type": "text", "text": (
            "For each beat_id pick the candidate that clearly shows the subject, else -1. Copy beat_id exactly as given "
            "(it is not a 1-based count). If the subject is a SPECIFIC named thing (a named ride, aircraft model, building, "
            "place or historic event), the image must be that exact thing, confirmed by the image and its title or "
            "description: a similar-looking different one is NOT acceptable (another coaster, another aircraft model, a "
            "modern photo for a historic event). If the subject is a KIND of thing (a Rubik's Cube, epoxy resin, a "
            "foam pit), any real photo of that kind of thing is correct. The picture must also fit what the narration "
            "says about it (clear vs opaque, the era, the scale, the material); an industrial product is not a craft "
            "material, a modern photo is not a historic one. Reject photos that prominently show numbers, scores, timers or text the "
            "narration does not say. Also reject: a recognisable face of a non-public "
            "person as the main subject, children, gore, a logo or watermark as the main subject, maps or charts that "
            "state facts. exact_subject must be true only when you are confident.")})
        try:
            r = llm.ask("You are a strict picture editor for a factual documentary channel.", content, VERIFY_SCHEMA,
                        effort="medium", max_tokens=6000, label="picture check", model=llm.SMALL)
            for ch in r.get("choices", []):
                bi, ci = int(ch["beat"]), int(ch["candidate"])
                if bi in asked and 0 <= ci < len(asked[bi]) and ch.get("exact_subject"):
                    chosen[bi] = asked[bi][ci]
        except Exception as e:  # noqa: BLE001 - no check means no verified pictures
            print(f"  picture check unavailable ({type(e).__name__})")
    # a beat about the same subject may reuse a verified picture
    by_subject = {beats[i]["visual"]["subject"].strip().lower(): c for i, c in chosen.items()}
    visuals, missing = [], []
    for i, b in enumerate(beats):
        bv = b["visual"]
        ov = bv.get("overlay") or {}
        overlay = {k: ov[k] for k in ("type", "value", "unit", "prefix")} if ov.get("type") in ("counter", "height") else None
        if bv.get("type") == "PHYSICS_DIAGRAM":
            params = {k: val for k, val in (bv.get("params") or {}).items() if val}
            visuals.append({"kind": "diagram", "diagram": bv["diagram"], "params": params, "subject": bv["subject"], "overlay": overlay})
            continue
        c = chosen.get(i) or by_subject.get(b["visual"]["subject"].strip().lower())
        if not c:
            missing.append(i)
            visuals.append(None)
            continue
        name = f"b{i + 1}.jpg"
        (OUT / name).write_bytes(c["data"])
        visuals.append({"kind": "photo", "src": f"trend/{name}",  # real photos only (edge-traced views lost detail)
                        "subject": b["visual"]["subject"], "url": c["url"], "motion": bv.get("motion", "push"), "overlay": overlay,
                        "credit": f"{c['title']}: {c['artist']}, {c['licence']}, via {c['via']} ({c['page']})"})
    # variety: one photo may illustrate at most two beats; a Short needs >= 3 different real pictures or diagrams
    uses: dict[str, int] = {}
    for i, v in enumerate(visuals):
        if v and v.get("kind") != "diagram":
            uses[v["url"]] = uses.get(v["url"], 0) + 1
            if uses[v["url"]] > 2:
                visuals[i] = None
                missing.append(i)
    distinct = len({v["url"] for v in visuals if v and v.get("kind") != "diagram"}) + len(
        {v["diagram"] for v in visuals if v and v.get("kind") == "diagram"})
    if distinct < 3:
        missing = sorted(set(missing) | {i for i, v in enumerate(visuals) if v})
        print(f"  only {distinct} different pictures: not enough variety")
    missing = sorted(set(missing))
    print(f"  pictures: {len(beats) - len(missing)} of {len(beats)} beats show a verified picture or an exact diagram")
    if missing:
        raise NoAccuratePicture(missing, visuals)
    return visuals


LIB_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["photos"],
              "properties": {"photos": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                  "required": ["cid", "ok", "exact", "shows", "label", "animatable"],
                  "properties": {"cid": {"type": "integer"}, "ok": {"type": "boolean"}, "exact": {"type": "boolean"},
                                 "shows": {"type": "string"},
                                 "label": {"type": "string"}, "animatable": {"type": "boolean"}}}}}}


def build_library(subjects: list[dict]) -> list[dict]:
    """Photo-first (owner rule 2026-12-16/17): find free photos of the story's real things, verify each one, and caption
    what it really shows. The script is then written only around these photos."""
    OUT.mkdir(parents=True, exist_ok=True)
    cands: list[dict] = []
    for sub in subjects[:8]:
        found: list[dict] = []
        for q in dict.fromkeys([" ".join((sub.get("query") or "").split()[:4]), " ".join(sub["subject"].split()[:3])]):
            if not q:
                continue
            for fn in (commons, openverse):
                try:
                    found += fn(q, 3)
                except Exception as e:  # noqa: BLE001
                    print(f"  picture search ({fn.__name__}) failed: {type(e).__name__}")
        n = 0
        for c in {c["url"]: c for c in found if c.get("url")}.values():
            if n >= 3:
                break
            try:
                c["data"] = prepare(c["url"], OUT / "_cand" / f"{abs(hash(c['url']))}.jpg")
            except Exception:  # noqa: BLE001
                continue
            c["subject"] = sub["subject"]
            cands.append(c)
            n += 1
    print(f"  picture library: {len(cands)} licensed candidates for {len(subjects[:8])} subjects")
    if not cands:
        return []
    content: list = []
    for k, c in enumerate(cands):
        content.append({"type": "text", "text": f"cid {k}. Looked for: {c['subject']}. File title: {c['title']}. Description: {c['desc']}"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                    "data": base64.standard_b64encode(c["data"]).decode()}})
    content.append({"type": "text", "text": (
        "For every cid: ok = true if it is a real, clear photo of what was looked for OR of the same kind of thing "
        "(owner 2026-12-17: honest, labelled stand-ins are allowed). exact = true only when it shows that exact item for a "
        "specific named thing (confirmed by the image and its title/description), or any real example when what was looked "
        "for is a kind of thing; exact = false for a similar example of a specific thing (e.g. a modern chairlift for the "
        "1936 original). Either way, with no recognisable face of a non-public person as the subject, no children, no gore, no logo or "
        "watermark as the subject, and no prominent numbers, scores or text. shows = a plain factual caption of what the "
        "photo really shows, max 12 words; name a species, model, place or date only if the title/description confirms it. "
        "label = 1-4 words in capitals naming only what is certain (e.g. 'CLOWNFISH', 'VELOCICOASTER, ORLANDO'). "
        "animatable = true only for a modern colour photo with NO people anywhere and not an archival, historic or "
        "engraved image, where subtle natural motion (water, clouds, smoke, light, a slow camera move) would look real.")})
    try:
        r = llm.ask("You are a strict picture editor for a factual documentary channel.", content, LIB_SCHEMA,
                    effort="medium", max_tokens=6000, label="picture library check", model=llm.SMALL)
    except Exception as e:  # noqa: BLE001
        print(f"  picture library check unavailable ({type(e).__name__})")
        return []
    lib = []
    for ph in r.get("photos", []):
        k = int(ph.get("cid", -1))
        if ph.get("ok") and 0 <= k < len(cands) and ph.get("shows"):
            c = cands[k]
            lib.append({"id": f"p{len(lib) + 1}", "subject": c["subject"], "caption": ph["shows"].strip(), "url": c["url"],
                        "label": (ph.get("label") or "").strip().upper()[:40], "animatable": bool(ph.get("animatable")),
                        "exact": bool(ph.get("exact")),
                        "data": c["data"], "credit": f"{c['title']}: {c['artist']}, {c['licence']}, via {c['via']} ({c['page']})"})
    print(f"  picture library: {len(lib)} verified photos")
    return lib


BOX_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["boxes"],
              "properties": {"boxes": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                  "required": ["beat_id", "found", "x0", "y0", "x1", "y1"],
                  "properties": {"beat_id": {"type": "integer"}, "found": {"type": "boolean"}, "x0": {"type": "number"},
                                 "y0": {"type": "number"}, "x1": {"type": "number"}, "y1": {"type": "number"}}}}}}


def frame_parts(plan: dict, lib: list[dict]) -> dict:
    """Where in each photo is the part the narrator names (focus.part)? -> {beat index: [x0, y0, x1, y1] fractions}.
    Parts that are not clearly visible are left out, so the camera only moves onto something that is really there."""
    by_id = {p["id"]: p for p in lib}
    # one request per thing to find: the focus part (key = beat index) and each callout (key = (beat, n))
    asks = []
    for i, b in enumerate(plan["beats"]):
        v = b["visual"]
        if v.get("type") != "REAL_PHOTO" or v.get("photo_id") not in by_id:
            continue
        if (v.get("focus") or {}).get("part"):
            asks.append((i, v["photo_id"], v["focus"]["part"]))
        for k, c in enumerate(v.get("callouts") or []):
            asks.append(((i, k), v["photo_id"], c["part"]))
    if not asks:
        return {}
    content: list = []
    for n, (key, pid, part) in enumerate(asks):
        content.append({"type": "text", "text": f"beat_id {n}: find '{part}' in this photo."})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                    "data": base64.standard_b64encode(by_id[pid]['data']).decode()}})
    content.append({"type": "text", "text": "For each beat_id: found = true only if that part is clearly visible; then give its "
                    "bounding box as fractions of the image width/height (0-1, x0<x1, y0<y1), snug around the part."})
    try:
        r = llm.ask("You locate objects in photos precisely.", content, BOX_SCHEMA, effort="low", max_tokens=3000, label="part framing", model=llm.SMALL)
    except Exception as e:  # noqa: BLE001
        print(f"  part framing unavailable ({type(e).__name__})")
        return {}
    out = {}
    for bx in r.get("boxes", []):
        x0, y0, x1, y1 = (max(0.0, min(1.0, float(bx[k]))) for k in ("x0", "y0", "x1", "y1"))
        if bx.get("found") and x1 - x0 > 0.02 and y1 - y0 > 0.02 and (x1 - x0) * (y1 - y0) < 0.8:
            n = int(bx["beat_id"])
            if 0 <= n < len(asks):
                out[asks[n][0]] = [round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3)]
    print(f"  part framing: {len(out)} of {len(asks)} named parts located")
    return out
