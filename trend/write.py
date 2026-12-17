"""Step 3 (animated route): write an ORIGINAL dossier-style script with its own sources, then fact-check it in a
separate pass, then turn it into the studio's episode files (episode.yml, evidence.yml, metadata.yml).

The format (owner's reference, 2026-12-15): a dark documentary "dossier" Short. Calm narrator, a timeline told year by
year, black grainy background, paper year tags and price/number tags, technical line drawings with a red accent,
archival-looking photos, serif captions with one red keyword, sources listed.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import yaml

from . import llm

PLAN_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["topic", "title", "description", "tags", "sources", "claims", "beats", "cover"],
    "properties": {
        "topic": {"type": "string"},
        "title": {"type": "string"},
        "description": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "sources": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["id", "title", "publisher", "date", "url", "kind"],
            "properties": {"id": {"type": "string"}, "title": {"type": "string"}, "publisher": {"type": "string"},
                           "date": {"type": "string"}, "url": {"type": "string"},
                           "kind": {"type": "string", "enum": ["standard", "official", "regulator", "scheme", "paper", "review", "manufacturer", "reference", "other"]}}}},
        "claims": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["id", "narration", "sources", "support", "limitations"],
            "properties": {"id": {"type": "string"}, "narration": {"type": "string"},
                           "sources": {"type": "array", "items": {"type": "string"}},
                           "support": {"type": "string"}, "limitations": {"type": "string"}}}},
        "beats": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["narration", "claims", "year", "tag", "label", "red", "illustrative", "visual"],
            "properties": {
                "narration": {"type": "string"}, "claims": {"type": "array", "items": {"type": "string"}},
                "year": {"type": "string"}, "tag": {"type": "string"}, "label": {"type": "string"},
                "red": {"type": "array", "items": {"type": "string"}}, "illustrative": {"type": "boolean"},
                "visual": {"type": "object", "additionalProperties": False,
                           "required": ["type", "subject", "queries", "kind", "motion", "diagram", "params", "overlay"],
                           "properties": {
                               "type": {"type": "string", "enum": ["REAL_PHOTO", "PHYSICS_DIAGRAM"]},
                               "subject": {"type": "string"},
                               "queries": {"type": "array", "items": {"type": "string"}},
                               "kind": {"type": "string", "enum": ["photo", "trace"]},
                               "motion": {"type": "string", "enum": ["push", "pull", "pan-left", "pan-right", "tilt-up", "tilt-down"]},
                               "diagram": {"type": "string", "enum": ["", "energy_track", "force_crest", "eddy_brake", "launch_profile"]},
                               "params": {"type": "object", "additionalProperties": False, "required": ["speed", "height"],
                                          "properties": {"speed": {"type": "string"}, "height": {"type": "string"}}},
                               "overlay": {"type": "object", "additionalProperties": False, "required": ["type", "value", "unit", "prefix"],
                                           "properties": {"type": {"type": "string", "enum": ["none", "counter", "height"]},
                                                          "value": {"type": "number"}, "unit": {"type": "string"},
                                                          "prefix": {"type": "string"}}}}}}}},
        "cover": {"type": "object", "additionalProperties": False, "required": ["lines", "red", "year"],
                  "properties": {"lines": {"type": "array", "items": {"type": "string"}},
                                 "red": {"type": "string"}, "year": {"type": "string"}}},
    },
}

STYLE = """FORMAT: a 30-45 second vertical Short in a dark documentary 'dossier' style, told by a calm, measured narrator.
- 6 to 9 beats. Each beat = 1 or 2 short sentences, about 4-6 seconds spoken (8-16 words). 85-120 words in total.
- Beat 1 is the hook and must work at frame 0: its FIRST sentence is a surprising question or exclamation about the
  topic, at most 10 words, ending in '?' or '!'. No 'In this video', no greetings, no channel name.
- Then a timeline: how this came to be or how it works, using concrete years, numbers and named objects.
- The last beat pays off the hook and echoes its words so the video loops.
- Plain, vivid British English. Numbers keep their units and qualifiers ('about', 'around', 'up to').
- Write narration exactly as it is spoken: units in words ('70 miles per hour', '100 degrees Celsius', '5 per cent'),
  no abbreviations or symbols in narration (no mph, km/h, °C, %, ~, &). Digits are fine. Prefer common words over
  rare proper names; use at most two unusual names in the whole script. (Tags and labels may use short forms.)
- For each beat give: year (a 4-digit year shown on a paper tag, or '' if none), tag (a short number/price tag
  like '~$400' or '52 hits' that repeats a number SPOKEN in that same beat, with its unit, or ''), label (for a REAL_PHOTO beat: the subject's short name in capitals so muted viewers know what they see, e.g. 'VELOCICOASTER, ORLANDO' or 'CONEY ISLAND, 1884'; for a diagram: 2-4 words like 'ARMOUR THICKNESS'),
  red (1-2 words from the beat's narration to show in red), illustrative (true if the picture is a simplification),
  and visual.
VISUAL PLANNING RULES (STRICT, owner 2026-12-17):
1. NO GENERIC ICON SUBSTITUTION: never a generic symbol (rocket, lightbulb, magnet, lightning bolt, arrow) standing in
   for a real place, historic event, machine or mechanism.
2. Classify every beat as one of two asset types:
   - REAL_PHOTO: mandatory for any named event, year, person, place or real-world machine. Give the exact subject,
     2-3 search queries for a verified public-domain / CC photo (Wikimedia Commons, Library of Congress, NASA, Flickr
     Commons), and a camera move (motion): push / pull / pan-left / pan-right / tilt-up / tilt-down. Use tilt-up to
     show height, pan along tracks or rows, push-in for a hook or detail.
   - PHYSICS_DIAGRAM: for forces, cause and effect, scale or a hidden mechanism, ONLY when one of these animated
     diagrams fits exactly: energy_track (height turning into speed on a track), force_crest (feeling heavier in a dip,
     weightless over a crest), eddy_brake (magnets braking a metal fin without contact), launch_profile (a launched
     train climbing a tall hill; params.speed and params.height like '70 mph', '155 ft'). If none fits, use REAL_PHOTO
     of the main subject (kind 'trace' shows that real photo as a technical line drawing).
3. TEXT AND DATA SEPARATION: numbers, labels and units are drawn by code, never in pictures. overlay: 'counter'
   (counts up to a spoken number, e.g. value 70, unit 'mph', prefix 'up to'), 'height' (a height scale, e.g. 50 'ft'),
   or 'none'. Every number in params or overlay must be spoken in that beat. Never show the same number twice (a beat
   with an overlay has no tag). Labels name only what the photo verifiably shows (say 'DOLPHINS' unless the species
   is certain from the photo's source).
4. EVERY BEAT MUST BE SHOWABLE: as a free photo of a real thing or as one of the listed diagrams. Do not write beats
   about software, algorithms, statistics, studies or ideas that cannot be photographed or drawn with those diagrams;
   say such points over a photo of the real thing they are about, or leave them out.
5. VISUAL PROOF CHECK: with the sound off, a viewer must still see WHAT real object is being discussed and HOW the fact
   works. The hook beat is always a REAL_PHOTO of the story's main real subject.
- PICTURES MUST SHOW THE ACTUAL THING (owner rule): every REAL_PHOTO beat's picture is a real photo or archival image of the
  exact thing that beat talks about. visual.subject names it precisely (e.g. 'Jurassic World VelociCoaster at
  Universal Islands of Adventure', 'Mauch Chunk Switchback Railway, Pennsylvania, 1800s', 'de Havilland Comet 1
  airliner'), never a vague category ('a roller coaster', 'an aircraft') when the beat is about a specific thing. When
  the beat is about a kind of thing in general (a Rubik's Cube, epoxy resin, a foam pit), the subject is that kind of
  thing and any real photo of it is correct. visual.queries: 2-3 SHORT search queries of 1-4 words each, the most
  common name first (e.g. 'VelociCoaster', 'Mauch Chunk', 'Rubik's Cube'); long descriptive queries find nothing.
- Choose subjects that are likely to have free photos (famous objects, places, machines, everyday things). Avoid
  beats whose only possible picture is of a little-known prototype, a private event or a document nobody published.
  kind 'photo' shows it as a photo; kind 'trace' shows the same real photo as a technical line drawing (use 'trace'
  for beats about a mechanism or a principle, with the story's main real subject as the subject).
- Abstract beats are about the main subject too: e.g. 'G-forces' -> subject = the coaster itself. Never a generic
  stand-in. The hook beat's subject must be the story's main real subject.
- Prefer stories whose subject is a real, photographed object, place or machine; avoid beats about things nobody
  could have photographed.
- cover: 2-3 short lines (max 4 words each) restating the hook, one word to show in red, an optional year.
- title: 35-60 characters, the hook sharpened, honest, no clickbait the video does not pay off, no all-caps.
- description: 1-2 sentences. tags: 5-8 lowercase tags."""

ACCURACY = """ACCURACY (non-negotiable):
- Research the story now with web search. Use primary or authoritative sources: official statements, government
  agencies, universities and museums, peer-reviewed papers, manufacturers, and major news outlets. Wikipedia only
  next to such a source. Never blogs, recipe or restaurant sites, shops, content farms, Baidu Baike or social posts.
  At least 3 sources.
- Every factual sentence must map to a claim; every claim cites sources that actually say it. News is stated exactly
  as the official source says it, with its qualifiers. If sources disagree, say 'reported' and keep the safer figure.
- No speculation, no rumours, no hype beyond the sources. Never name or describe private individuals.
- ORIGINALITY: do not copy, paraphrase or follow the structure of the trending video or any creator's script. Do not
  use their footage, characters, catchphrases or likeness. You are making an independent explainer on the same topic.
- claim ids: T-001, T-002, ... ; source ids: s1, s2, ..."""

CHECK_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["claims", "unsourced_sentences", "ok", "notes"],
    "properties": {
        "claims": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["id", "verdict", "note"],
            "properties": {"id": {"type": "string"}, "verdict": {"type": "string", "enum": ["supported", "qualified", "unsupported"]},
                           "note": {"type": "string"}}}},
        "unsourced_sentences": {"type": "array", "items": {"type": "string"}},
        "ok": {"type": "boolean"}, "notes": {"type": "string"}},
}


_SPOKEN = [
    (r"(\d)\s?mph\b", r"\1 miles per hour"), (r"\bmph\b", "miles per hour"),
    (r"(\d)\s?km/h\b", r"\1 kilometres per hour"), (r"(\d)\s?kph\b", r"\1 kilometres per hour"),
    (r"(\d)\s?°C\b", r"\1 degrees Celsius"), (r"(\d)\s?°F\b", r"\1 degrees Fahrenheit"), (r"(\d)\s?°", r"\1 degrees"),
    (r"(\d)\s?%", r"\1 per cent"), (r"~\s?(?=[\d$£€])", "about "), (r"\s&\s", " and "),
    (r"(\d)\s?km\b", r"\1 kilometres"), (r"(\d)\s?kg\b", r"\1 kilograms"), (r"(\d)\s?cm\b", r"\1 centimetres"),
    (r"(\d)\s?mm\b", r"\1 millimetres"), (r"(\d)\s?ft\b", r"\1 feet"), (r"(\d)\s?lb?s\b", r"\1 pounds"),
]


def spoken(text: str) -> str:
    """Narration as it is spoken: units and symbols written out, so the voice, captions and checks agree."""
    for pat, rep in _SPOKEN:
        text = re.sub(pat, rep, text)
    return re.sub(r"\s{2,}", " ", text).strip()


def write(item: dict, now: dt.datetime, feedback: str = "") -> dict:
    system = ("You write accurate, gripping animated explainer Shorts for the channel 'What Hides Inside'.\n" + STYLE + "\n" + ACCURACY)
    prompt = (f"Today is {now:%d %B %Y}. Today's most-viewed video is about: {item['topic']}\n"
              f"Why it is trending: {item['why_trending']}\nSuggested angle: {item['angle']}\n"
              "Research the story and write the Short as JSON.")
    if feedback:
        prompt += "\n\nA fact-checker rejected the previous draft. Fix every point (drop any claim you cannot source):\n" + feedback
    return llm.ask(system, prompt, PLAN_SCHEMA, search=7, fetch=3, effort="high", max_tokens=32000, label="script")


def factcheck(plan: dict) -> dict:
    system = ("You are an independent fact-checker. You did not write this script. Open the cited sources (web_fetch) "
              "and search when needed. A claim is 'supported' only if a cited source says it; 'qualified' if true with "
              "the qualifier the narration already gives; otherwise 'unsupported'. A claim whose only sources are blogs, recipe or "
              "restaurant sites, shops, content farms, Baidu Baike or social posts is 'unsupported'. Also list any narration sentence that "
              "states a NEW fact not covered by a claim. Rhetorical questions, the hook question, and closing lines that "
              "only restate facts already covered by claims are not unsourced. Judge substance, not wording: a claim "
              "phrased a little differently from the source is fine if the meaning matches. ok = no unsupported claims "
              "and no unsourced sentences.")
    body = {"sources": plan["sources"], "claims": plan["claims"], "narration": [b["narration"] for b in plan["beats"]],
            "title": plan["title"], "cover": plan["cover"]}
    return llm.ask(system, json.dumps(body, ensure_ascii=False), CHECK_SCHEMA, search=3,
                   fetch=min(12, len(plan["sources"]) + 3), effort="high", max_tokens=16000, label="fact-check")


def revise(plan: dict, feedback: str) -> dict:
    """Fix only what the fact-checker flagged (cheaper and safer than a full rewrite): reword a claim to what its
    source says, or drop the claim and its sentence/beat. No new claims, no new sources."""
    system = ("You edit a fact-checked Shorts script. Change ONLY what the fact-checker flagged: reword the flagged claim "
              "to exactly what its source supports, or remove that claim and the narration that states it (drop a whole "
              "beat if needed, keeping 6-9 beats and the hook). Do not add new facts, claims or sources. Keep every other "
              "field identical. Return the full corrected script as JSON.\n" + STYLE)
    prompt = "Script:\n" + json.dumps(plan, ensure_ascii=False) + "\n\nFact-checker's problems:\n" + feedback
    return llm.ask(system, prompt, PLAN_SCHEMA, effort="medium", max_tokens=32000, label="script fix")


def feedback_from(chk: dict) -> str:
    bad = [f"{c['id']}: {c['note']}" for c in chk.get("claims", []) if c["verdict"] == "unsupported"]
    bad += [f"Unsourced: {s}" for s in chk.get("unsourced_sentences", [])]
    return "\n".join(bad + ([chk["notes"]] if chk.get("notes") else []))


def lint(plan: dict) -> list[str]:
    """Cheap structural checks before spending on a render."""
    errs = []
    words = sum(len(b["narration"].split()) for b in plan["beats"])
    if not 6 <= len(plan["beats"]) <= 10:
        errs.append(f"{len(plan['beats'])} beats (want 6-9)")
    if not 70 <= words <= 135:
        errs.append(f"{words} words (want 85-120)")
    ids = {c["id"] for c in plan["claims"]}
    srcs = {s["id"] for s in plan["sources"]}
    for b in plan["beats"]:
        for c in b["claims"]:
            if c not in ids:
                errs.append(f"beat cites unknown claim {c}")
    for c in plan["claims"]:
        if not re.fullmatch(r"T-\d{3}", c["id"]):
            errs.append(f"bad claim id {c['id']}")
        for s in c["sources"]:
            if s not in srcs:
                errs.append(f"{c['id']} cites unknown source {s}")
    for i, b in enumerate(plan["beats"]):
        nums = re.findall(r"\d+(?:\.\d+)?", (b.get("tag") or "").replace(",", ""))
        spoken = b["narration"].replace(",", "")
        spoken_nums = set(re.findall(r"\d+(?:\.\d+)?", spoken))
        if nums and not all(n in spoken_nums for n in nums):
            errs.append(f"beat {i + 1}: tag '{b['tag']}' must show exactly the number(s) spoken in that beat")
        lab_nums = re.findall(r"\d+(?:\.\d+)?", (b.get("label") or "").replace(",", ""))
        if lab_nums and not all(n in spoken_nums for n in lab_nums):
            errs.append(f"beat {i + 1}: label '{b['label']}' shows a number not spoken in that beat")
    diagrams = {"energy_track", "force_crest", "eddy_brake", "launch_profile"}
    for i, b in enumerate(plan["beats"]):
        v = b.get("visual") or {}
        spoken_b = b["narration"].replace(",", "")
        if v.get("type") == "PHYSICS_DIAGRAM":
            if i == 0:
                errs.append("beat 1 (the hook) must be a REAL_PHOTO of the main subject")
            if v.get("diagram") not in diagrams:
                errs.append(f"beat {i + 1}: PHYSICS_DIAGRAM needs one of {sorted(diagrams)} (else use REAL_PHOTO)")
            for val in (v.get("params") or {}).values():
                if re.findall(r"\d+", val) and not any(n in spoken_b for n in re.findall(r"\d+", val)):
                    errs.append(f"beat {i + 1}: diagram label '{val}' is not spoken in that beat")
        elif len((v.get("subject") or "").split()) < 2 or not v.get("queries"):
            errs.append(f"beat {i + 1}: picture subject must name the exact real thing (with search queries)")
        ov = v.get("overlay") or {}
        if ov.get("type") in ("counter", "height") and (b.get("tag") or "").strip():
            errs.append(f"beat {i + 1}: use either a tag or an overlay for a number, not both")
        if ov.get("type") in ("counter", "height"):
            num = f"{ov.get('value', 0):g}"
            if num not in spoken_b:
                errs.append(f"beat {i + 1}: overlay number {num} is not spoken in that beat")
    if not 20 <= len(plan["title"]) <= 70:
        errs.append("title length")
    return errs


VOICE = {"engine": "qwen-design",
         "design": ("A calm, measured British man in his late thirties, documentary narrator. Low, warm, clear voice, "
                    "steady and confident, brisk energetic pace with no long pauses, serious but intriguing, like a premium history documentary.")}


def drop_beats(plan: dict, missing: list[int]) -> dict:
    """Remove beats that have no verified picture of their subject (never the hook)."""
    keep = [b for i, b in enumerate(plan["beats"]) if i not in missing]
    used = {c for b in keep for c in b["claims"]}
    return {**plan, "beats": keep, "claims": [c for c in plan["claims"] if c["id"] in used]}


def build_episode(plan: dict, chk: dict, item: dict, ep_id: str, folder: Path, visuals: list[dict], now: dt.datetime) -> None:
    """Write episodes/<folder>/{evidence.yml, metadata.yml, short-1/episode.yml}."""
    folder.mkdir(parents=True, exist_ok=True)
    verdict = {c["id"]: c["verdict"] for c in chk.get("claims", [])}
    stamp = f"fact-verification:{now:%Y-%m-%d}:independent-model-pass"
    today = now.strftime("%Y-%m-%d")
    ledger = {
        "pilot": "T",
        "sources": [{"id": s["id"], "title": s["title"][:200], "publisher": s["publisher"][:120], "date": s.get("date", ""),
                     "url": s["url"], "kind": s["kind"], "accessed": today} for s in plan["sources"]],
        "claims": [{"id": c["id"], "narration": c["narration"], "sources": c["sources"], "support": c["support"],
                    "limitations": c.get("limitations", ""), "verdict": verdict.get(c["id"], "pending"),
                    "reviewer": stamp if c["id"] in verdict else ""} for c in plan["claims"]],
    }
    (folder / "evidence.yml").write_text(yaml.safe_dump(ledger, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    scenes = []
    n = len(plan["beats"])
    for i, (b, vis) in enumerate(zip(plan["beats"], visuals)):
        scenes.append({
            "id": f"b{i + 1}", "component": "Dossier", "narration": spoken(b["narration"]), "claims": b["claims"],
            "illustrative": (vis or {}).get("kind") in ("diagram", "trace") or bool(b["illustrative"] and (vis or {}).get("kind") != "photo"), "pad_before": 0.0 if i == 0 else 0.12, "pad_after": 0.9 if i == n - 1 else 0.22,
            "props": {"index": i, "total": n, "year": b["year"], "tag": b["tag"], "label": b["label"], "red": b["red"],
                      "visual": vis, "seed": i * 7 + 3, "sfx": {"start": "thud" if i == 0 else "whoosh"}},
        })
    ep = {"spec_version": "1.0", "id": ep_id, "pilot": "T", "kind": "short", "title_working": plan["title"],
          "composition": ep_id, "width": 1080, "height": 1920, "voice_engine": VOICE,
          "music": {"mood": "tension", "seed": int(now.strftime("%d")) + 1, "level_db": -21}, "pronunciations": {},
          "scenes": scenes}
    (folder / "short-1").mkdir(exist_ok=True)
    (folder / "short-1" / "episode.yml").write_text(yaml.safe_dump(ep, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    meta = {"title": plan["title"], "description": plan["description"], "tags": plan["tags"], "topic": plan["topic"],
            "trend_source": {k: item.get(k) for k in ("ref", "topic", "why_trending", "views", "owner_type")},
            "cover": plan["cover"], "image_credits": [v["credit"] for v in visuals if v.get("credit")]}
    (folder / "metadata.yml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
