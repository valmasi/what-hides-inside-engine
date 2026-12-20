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
                           "required": ["type", "photo_id", "motion", "diagram", "params", "overlay", "focus", "switch", "callouts", "mechanism"],
                           "properties": {
                               "type": {"type": "string", "enum": ["REAL_PHOTO", "PHYSICS_DIAGRAM", "MECHANISM"]},
                               "mechanism": {"type": "object", "additionalProperties": False, "required": ["subject", "parts", "sequence"],
                                             "properties": {"subject": {"type": "string"},
                                                            "parts": {"type": "array", "items": {"type": "string"}},
                                                            "sequence": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                                         "required": ["word", "happens"],
                                                                         "properties": {"word": {"type": "string"}, "happens": {"type": "string"}}}}}},
                               "photo_id": {"type": "string"},
                               "motion": {"type": "string", "enum": ["push", "pull", "pan-left", "pan-right", "tilt-up", "tilt-down"]},
                               "diagram": {"type": "string", "enum": ["", "timeline", "steps", "compare", "energy_track", "force_crest", "eddy_brake", "launch_profile"]},
                               "params": {"type": "object", "additionalProperties": False, "required": ["speed", "height", "title", "items"],
                                          "properties": {"speed": {"type": "string"}, "height": {"type": "string"}, "title": {"type": "string"},
                                                         "items": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                                   "required": ["label", "value", "word"],
                                                                   "properties": {"label": {"type": "string"}, "value": {"type": "string"},
                                                                                  "word": {"type": "string"}}}}}},
                               "callouts": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                            "required": ["part", "label", "word"],
                                            "properties": {"part": {"type": "string"}, "label": {"type": "string"}, "word": {"type": "string"}}}},
                               "overlay": {"type": "object", "additionalProperties": False, "required": ["type", "value", "unit", "prefix"],
                                           "properties": {"type": {"type": "string", "enum": ["none", "counter", "height"]},
                                                          "value": {"type": "number"}, "unit": {"type": "string"},
                                                          "prefix": {"type": "string"}}},
                               "focus": {"type": "object", "additionalProperties": False, "required": ["word", "part"],
                                         "properties": {"word": {"type": "string"}, "part": {"type": "string"}}},
                               "switch": {"type": "object", "additionalProperties": False, "required": ["photo_id", "at_word"],
                                          "properties": {"photo_id": {"type": "string"}, "at_word": {"type": "string"}}}}}}}},
        "cover": {"type": "object", "additionalProperties": False, "required": ["lines", "red", "year"],
                  "properties": {"lines": {"type": "array", "items": {"type": "string"}},
                                 "red": {"type": "string"}, "year": {"type": "string"}}},
    },
}

STYLE = """FORMAT: a 30-45 second vertical Short in a dark documentary 'dossier' style, told by a calm, measured narrator.
- 6 to 9 beats. Each beat = 1 or 2 short sentences, about 3-6 seconds spoken (8-16 words, never over 20). 80-110 words in total (30-42 seconds: longer Shorts lose viewers). The hook sentence: at most 10 words, ending with ? or !. The last sentence repeats the hook's key words so the Short loops.
- Beat 1 is the hook and must work at frame 0: its FIRST sentence is a surprising question or exclamation about the
  topic, at most 10 words, ending in '?' or '!'. No 'In this video', no greetings, no channel name.
- Then a timeline: how this came to be or how it works, using concrete years, numbers and named objects.
  When the true story fits one, use a proven story shape (from claude-shorts-skills, adapted):
  * EVOLUTION LADDER ("how it was invented"): each step is a real earlier version whose problem the next step fixed,
    ending on today's version; every rung is a sourced fact and a photo of that real thing.
  * MOCKED, THEN PROVEN RIGHT: an idea or person was doubted (sourced), then a real event proved it right.
  * Otherwise the plain timeline or hidden-mechanism shape. Never bend facts to fit a shape.
- The last beat pays off the hook and echoes its words so the video loops.
- Plain, vivid British English. Numbers keep their units and qualifiers ('about', 'around', 'up to').
- Write narration exactly as it is spoken: units in words ('70 miles per hour', '100 degrees Celsius', '5 per cent'),
  no abbreviations or symbols in narration (no mph, km/h, °C, %, ~, &). Digits are fine. Prefer common words over
  rare proper names; use at most two unusual names in the whole script. (Tags and labels may use short forms.)
- For each beat give: year (a 4-digit year shown on a paper tag, or '' if none), tag (a short number tag like
  '52 hits' that repeats exactly a number SPOKEN in that beat, with its unit, or ''), label (REAL_PHOTO beat: what the
  photo shows, in capitals, taken from its library caption, e.g. 'VELOCICOASTER, ORLANDO'; diagram: 2-4 words),
  red (1-2 words from the beat's narration to show in red), illustrative (true for diagrams), and visual.
VISUAL PLANNING RULES (STRICT, owner 2026-12-17):
1. NO GENERIC ICON SUBSTITUTION: never a symbol standing in for a real place, event, machine or mechanism.
2. PICTURE LIBRARY: you are given a library of VERIFIED free photos (id + caption of what each really shows). Every
   REAL_PHOTO beat uses one photo_id from it whose caption shows exactly what that beat's sentence is about. You may
   not use any other picture. If a point cannot be shown with a library photo or a diagram below, LEAVE IT OUT.
   Each photo at most twice; at least 4 different photos; the hook beat (beat 1) is a REAL_PHOTO.
   HONEST STAND-INS (owner 2026-12-17): photos marked [SIMILAR EXAMPLE] show the same kind of thing, not the exact one.
   Prefer exact photos; use a similar example only when no exact photo exists, at most 3 per Short. The video labels
   it on screen ("SIMILAR ... · NOT THE ORIGINAL"); never put a year tag on it and never word the sentence as if the
   picture were the original ("this is the 1936 lift").
   Camera move (motion): push / pull / pan-left / pan-right / tilt-up / tilt-down (tilt-up shows height, pans follow
   tracks or rows, push-in for a hook or a detail).
2b. PICTURES IN STEP WITH THE VOICE (owner 2026-12-18): the viewer must see each thing at the moment it is named.
   - Each beat's first photo shows what the beat's first sentence is about.
   - switch: if the beat names a second thing that has its own library photo, cut to it ON the word that names it
     (switch.photo_id + switch.at_word = that exact word from the narration, e.g. 'lever'); else both "".
   - focus: if the sentence names a visible PART of the pictured thing (the screws round the rim, the strainer lever,
     the wing flap), set focus.word = the word that names it and focus.part = a short plain description of that part
     as it appears in the photo; the camera moves onto it as it is spoken. Else both "". Only parts you can be sure
     are visible in that photo (its caption says so).
2b2. THE MECHANISM, MOVING (owner 2026-12-18: "real moving animation with accuracy and precision to explain
   something"): every Short has 1 or 2 MECHANISM beats (never beat 1): the moment the Short explains HOW the thing
   works inside. That beat is drawn as a precise moving cutaway of the real mechanism (built and physics-checked
   separately), so write it for that: visual.type MECHANISM, visual.mechanism = {subject: what the cutaway shows,
   e.g. 'side section of a mechanical keyboard switch', parts: 3-6 real parts by their proper names, sequence: 2-4
   {word: a word spoken in THIS beat, happens: what moves at that word, e.g. 'stem pushes the metal leaf onto the
   contact'}}. photo_id = a library photo of the real thing (shown as a small inset: true photo + animation).
   The narration of a MECHANISM beat walks through cause -> effect in order, in concrete words (press, slides,
   pushes, closes, flows...). Only mechanisms the sources describe; no invented parts.
   NAMES AND DATES NEED THEIR OWN PICTURE: a beat may name a person, an event or a year only when its photo shows
   exactly that (the person's portrait, the patent drawing, the event itself, per the photo's caption). Otherwise
   describe without the name/date, or leave it out. A timeline's background photo must be the very thing the
   timeline is about (not an older or different object).
   ALL of the how-it-works-inside explanation goes in the MECHANISM beat(s) (two consecutive MECHANISM beats if it
   needs two steps). A photo cannot show hidden internal motion, so REAL_PHOTO beats never explain internal workings:
   they show and name the real thing, its history, its scale, where it is used, what goes wrong - things a photo
   shows.
2c. ANIMATION IN EVERY SHORT (owner 2026-12-18: "true photos + animations" to explain better): at least 2 beats must
   animate the explanation, using any of:
   - callouts on a REAL_PHOTO: up to 3 {part, label, word}: a red pin + leader line + 1-3 word label appears on that
     visible part of the photo exactly when its word is spoken (e.g. part 'the strainer lever on the side', label
     'STRAINER', word 'lever'). Only parts the photo's caption shows.
   - focus (above), or one of these animated diagrams (PHYSICS_DIAGRAM, photo_id ''):
     timeline: params.items = 2-5 {value: a spoken year, label: 2-4 words, word: the year as spoken} for a history beat;
     steps: params.items = 2-5 {label: 2-4 words, value: '', word: the word that names that step} for how it works;
     compare: params.items = 2-4 {label, value: a spoken number with its unit, word: that number} for sizes/amounts.
     params.title: 2-4 words. Every year and number in items must be spoken in that beat. A diagram beat may set
     photo_id to a library photo of the real thing it explains (REQUIRED for timeline / steps / compare): it is shown
     dimmed behind the animation. Never write a beat about something (an event, a person, a machine) that no library
     photo shows and no diagram can draw: cut it instead.
3. PHYSICS_DIAGRAM only when one fits exactly: energy_track (height turning into speed on a track), force_crest
   (heavier in a dip, weightless over a crest), eddy_brake (magnets braking a metal fin without contact),
   launch_profile (a launched train climbing a tall hill; params.speed / params.height like '70 mph', '155 ft').
   Diagram beats set photo_id ''.
4. TEXT AND DATA SEPARATION: numbers are drawn by code. overlay: 'counter' (counts up to a spoken number: value 70,
   unit 'mph', prefix 'up to'), 'height' (a height scale: 50 'ft') or 'none'. Every number in params, overlay, tag or
   label must be spoken in that beat; never show a number twice (a beat with an overlay has no tag). Labels claim
   only what the photo's caption says (e.g. 'DOLPHINS', not a species the caption does not name).
5. VISUAL PROOF CHECK: with the sound off, a viewer must still see WHAT real thing is discussed and HOW it works.
   Write the story around the library: if the library is thin on a point, the script is shorter, not vaguer.
- cover: 2-3 short lines (max 4 words each) restating the hook, one word to show in red, an optional year.
- title: 35-60 characters, the hook sharpened, honest, no clickbait the video does not pay off, no all-caps.
- description: 1-2 sentences. tags: 5-8 lowercase tags.
CREATIVE CHOICES (antialgorithm method, owner 2026-12-17; accuracy and the rules above always win):
- For the title, the hook, the cover lines and the description, first name the default to yourself ("the default
  here is X": the line any channel would post about this story) and do not use it unless this story truly asks for it.
- Move away using what is specific to THIS story and its pictures: a concrete detail a person could see, touch or do
  there, an unexpected but true angle, plain words over impressive ones. A line that could be pasted onto another
  video is too general: rewrite it until it could not.
- Do not swap one cliche for its known opposite. Odd is not the goal: every choice needs a reason from this story.
- Avoid the marks of default AI copy: hype questions, mirrored two-half slogans, things in threes by habit, set
  phrases that fit any product, big claims with nothing behind them, feelings named outright, exclamation-mark cheers,
  and a last line that sums up or ties a bow (the loop ending echoes the hook's words; it does not summarise).
- Never invent a fact to sound concrete: concrete details come only from the sources and the pictures."""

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


def library_text(lib: list[dict]) -> str:
    return "\n".join(f"{p['id']}: {p['caption']} (looked for: {p['subject']})"
                     + ("" if p.get("exact", True) else " [SIMILAR EXAMPLE, not the exact thing: shown with an on-screen "
                        "label saying so]") for p in lib)


def standin_label(p: dict) -> str:
    """On-screen label for an honest stand-in (owner 2026-12-17)."""
    base = (p.get("label") or "").split(",")[0].strip()
    return f"SIMILAR {base} · NOT THE ORIGINAL" if base and len(base) <= 18 else "SIMILAR EXAMPLE · NOT THE ORIGINAL"


def write(item: dict, now: dt.datetime, lib: list[dict], feedback: str = "") -> dict:
    system = ("You write accurate, gripping animated explainer Shorts for the channel 'What Hides Inside'.\n" + STYLE + "\n" + ACCURACY)
    prompt = (f"Today is {now:%d %B %Y}. Today's most-viewed video is about: {item['topic']}\n"
              f"Why it is trending: {item['why_trending']}\nSuggested angle: {item['angle']}\n"
              f"PICTURE LIBRARY (verified real photos you may use):\n{library_text(lib)}\n"
              "Research the story and write the Short as JSON, built around these pictures.")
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


def revise(plan: dict, feedback: str, lib: list[dict]) -> dict:
    """Fix only what the fact-checker flagged (cheaper and safer than a full rewrite): reword a claim to what its
    source says, or drop the claim and its sentence/beat. No new claims, no new sources."""
    system = ("You edit a fact-checked Shorts script. Change ONLY what the fact-checker flagged: reword the flagged claim "
              "to exactly what its source supports, or remove that claim and the narration that states it (drop a whole "
              "beat if needed, keeping 6-9 beats and the hook). Do not add new facts, claims or sources. Keep every other "
              "field identical. Return the full corrected script as JSON.\n" + STYLE)
    prompt = ("PICTURE LIBRARY (the only photos allowed):\n" + library_text(lib) + "\n\nScript:\n"
              + json.dumps(plan, ensure_ascii=False) + "\n\nProblems to fix:\n" + feedback)
    return llm.ask(system, prompt, PLAN_SCHEMA, effort="medium", max_tokens=32000, label="script fix")


def feedback_from(chk: dict) -> str:
    bad = [f"{c['id']}: {c['note']}" for c in chk.get("claims", []) if c["verdict"] == "unsupported"]
    bad += [f"Unsourced: {s}" for s in chk.get("unsourced_sentences", [])]
    return "\n".join(bad + ([chk["notes"]] if chk.get("notes") else []))


SIMILAR: set[str] = set()  # photo ids that are honest stand-ins (set by the run from the picture library)
RECORDS: dict[str, str] = {}  # photo id -> its caption + label + credit, lower case (set by the run)


def lint(plan: dict, lib_ids: set | None = None) -> list[str]:
    """Cheap structural checks before spending on a render."""
    errs = []
    words = sum(len(b["narration"].split()) for b in plan["beats"])
    if not 5 <= len(plan["beats"]) <= 10:
        errs.append(f"{len(plan['beats'])} beats (want 6-9)")
    if not 70 <= words <= 115:
        errs.append(f"{words} words (want 80-110: the Short must land at 30-42 seconds; longer Shorts lose viewers)")
    if plan["beats"]:
        hook = plan["beats"][0]["narration"].strip()
        first = re.split(r"(?<=[.?!])\s+", hook)[0]
        if len(first.split()) > 10:
            errs.append(f"hook sentence has {len(first.split())} words (max 10: it must be said within 3 seconds)")
        if not first.endswith(("?", "!")):
            errs.append("the hook sentence must end with ? or ! (a question or a surprise)")
        stop = {"the", "a", "an", "and", "or", "of", "to", "in", "on", "it", "is", "was", "that", "this", "you", "your",
                "for", "with", "at", "by", "as", "are", "be", "its", "it's", "from", "but", "so", "how", "why", "what"}
        cw = lambda t: {w for w in re.findall(r"[a-z0-9']+", t.lower()) if w not in stop and len(w) > 2}
        last = re.split(r"(?<=[.?!])\s+", plan["beats"][-1]["narration"].strip())[-1]
        if cw(first) and len(cw(first) & cw(last)) / len(cw(first)) < 0.15:
            errs.append("the last sentence must echo the hook's key words so the Short loops back to its start")
    for i, b in enumerate(plan["beats"]):
        if len(b["narration"].split()) > 20:
            errs.append(f"beat {i + 1}: {len(b['narration'].split())} words (max 20: a picture change at least every ~6 s)")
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
    diagrams = {"timeline", "steps", "compare", "energy_track", "force_crest", "eddy_brake", "launch_profile"}
    animated = 0
    uses: dict[str, int] = {}
    standins = 0
    for i, b in enumerate(plan["beats"]):
        v = b.get("visual") or {}
        spoken_b = b["narration"].replace(",", "")
        if v.get("type") == "PHYSICS_DIAGRAM":
            if i == 0:
                errs.append("beat 1 (the hook) must be a REAL_PHOTO")
            if v.get("diagram") not in diagrams:
                errs.append(f"beat {i + 1}: PHYSICS_DIAGRAM needs one of {sorted(diagrams)}")
            animated += 1
            prm = v.get("params") or {}
            for key in ("speed", "height"):
                val = prm.get(key) or ""
                if re.findall(r"\d+", val) and not any(n in spoken_b for n in re.findall(r"\d+", val)):
                    errs.append(f"beat {i + 1}: diagram label '{val}' is not spoken in that beat")
            items = prm.get("items") or []
            if v.get("diagram") in ("timeline", "steps", "compare"):
                if lib_ids and v.get("photo_id") not in lib_ids:
                    errs.append(f"beat {i + 1}: a {v.get('diagram')} needs photo_id = the library photo of the real thing "
                                "it is about (shown dimmed behind the animation)")
                if not 2 <= len(items) <= 5:
                    errs.append(f"beat {i + 1}: {v.get('diagram')} needs 2-5 items")
                for it in items:
                    for n in re.findall(r"\d+(?:\.\d+)?", (it.get("value") or "").replace(",", "")):
                        if n not in spoken_b:
                            errs.append(f"beat {i + 1}: '{it.get('value')}' is not spoken in that beat")
        else:
            pid = v.get("photo_id", "")
            if lib_ids is not None and pid not in lib_ids:
                errs.append(f"beat {i + 1}: photo_id '{pid}' is not in the picture library")
            uses[pid] = uses.get(pid, 0) + 1
            spoken_words = {re.sub(r"[^a-z0-9']", "", w.lower()) for w in b["narration"].split()}
            fo, sw = v.get("focus") or {}, v.get("switch") or {}
            if fo.get("part") and re.sub(r"[^a-z0-9']", "", (fo.get("word") or "").lower()) not in spoken_words:
                errs.append(f"beat {i + 1}: focus.word '{fo.get('word')}' must be one word spoken in that beat")
            if sw.get("photo_id"):
                if lib_ids is not None and sw["photo_id"] not in lib_ids:
                    errs.append(f"beat {i + 1}: switch photo '{sw['photo_id']}' is not in the picture library")
                if re.sub(r"[^a-z0-9']", "", (sw.get("at_word") or "").lower()) not in spoken_words:
                    errs.append(f"beat {i + 1}: switch.at_word '{sw.get('at_word')}' must be one word spoken in that beat")
                uses[sw["photo_id"]] = uses.get(sw["photo_id"], 0) + 1
            cos = v.get("callouts") or []
            if len(cos) > 3:
                errs.append(f"beat {i + 1}: at most 3 callouts")
            for c in cos:
                if re.sub(r"[^a-z0-9']", "", (c.get("word") or "").lower()) not in spoken_words:
                    errs.append(f"beat {i + 1}: callout word '{c.get('word')}' must be spoken in that beat")
            if cos or (fo.get("part")):
                animated += 1
            if lib_ids is not None and pid in SIMILAR:
                standins += 1
                if b.get("year"):
                    errs.append(f"beat {i + 1}: no year tag on a similar-example photo")
        ov = v.get("overlay") or {}
        if ov.get("type") in ("counter", "height") and (b.get("tag") or "").strip():
            errs.append(f"beat {i + 1}: use either a tag or an overlay for a number, not both")
        if ov.get("type") in ("counter", "height"):
            num = f"{ov.get('value', 0):g}"
            if num not in spoken_b:
                errs.append(f"beat {i + 1}: overlay number {num} is not spoken in that beat")
    mechs = [i for i, b in enumerate(plan["beats"]) if b["visual"].get("type") == "MECHANISM"]
    if lib_ids is not None and not 1 <= len(mechs) <= 2:
        errs.append(f"{len(mechs)} MECHANISM beats: every Short needs 1-2 (the moving cutaway of how the thing works)")
    for i in mechs:
        b = plan["beats"][i]
        m = b["visual"].get("mechanism") or {}
        if i == 0:
            errs.append("beat 1 (the hook) cannot be a MECHANISM")
        seq = m.get("sequence") or []
        if not 2 <= len(seq) <= 4:
            errs.append(f"beat {i + 1}: mechanism.sequence needs 2-4 steps")
        bw = {re.sub(r"[^a-z0-9']", "", w.lower()) for w in b["narration"].split()}
        for st in seq:
            if re.sub(r"[^a-z0-9']", "", (st.get("word") or "").lower()) not in bw:
                errs.append(f"beat {i + 1}: mechanism word '{st.get('word')}' is not spoken in that beat")
        if not 3 <= len(m.get("parts") or []) <= 6:
            errs.append(f"beat {i + 1}: mechanism.parts needs 3-6 real parts")
        if lib_ids and b["visual"].get("photo_id") not in lib_ids:
            errs.append(f"beat {i + 1}: a MECHANISM needs photo_id = the library photo of the real thing (inset)")
    animated += len(mechs)
    # a year said over a photo must be in that photo's own record (the strict picture review fails it otherwise,
    # after the expensive steps): use a photo of that moment, or say it without the year
    if RECORDS:
        for i, b in enumerate(plan["beats"]):
            v = b["visual"]
            if v.get("type") == "MECHANISM":
                continue
            rec = RECORDS.get(v.get("photo_id") or "", "")
            for yr in re.findall(r"\b(1[0-9]{3}|20[0-9]{2})\b", b["narration"]):
                if v.get("type") == "PHYSICS_DIAGRAM" and v.get("diagram") == "timeline":
                    continue
                if yr not in rec:
                    errs.append(f"beat {i + 1} says {yr}, but its photo's record does not show {yr}: pick a photo of that "
                                "moment or drop the year from this beat")
    if lib_ids is not None and animated < 2:
        errs.append(f"only {animated} animated beat(s): at least 2 beats need callouts, a focus or an animated diagram")
    if standins > 3:
        errs.append(f"{standins} similar-example photos (at most 3)")
    if any(n > 2 for n in uses.values()):
        errs.append("a photo is used for more than two beats")
    distinct = len([k for k in uses if k]) + len({b["visual"].get("diagram") for b in plan["beats"] if b["visual"].get("type") == "PHYSICS_DIAGRAM"})
    if lib_ids is not None and distinct < 4:
        errs.append(f"only {distinct} different pictures/diagrams (need at least 4)")
    if not 20 <= len(plan["title"]) <= 70:
        errs.append("title length")
    return errs


def visuals_from(plan: dict, lib: list[dict], out: Path, boxes: dict | None = None) -> list[dict]:
    """Episode visuals: library photos (written to the runner) or diagrams. Labels come from the plan."""
    by_id = {p["id"]: p for p in lib}
    out.mkdir(parents=True, exist_ok=True)
    vis = []
    for i, b in enumerate(plan["beats"]):
        v = b["visual"]
        ov = v.get("overlay") or {}
        overlay = {k: ov[k] for k in ("type", "value", "unit", "prefix")} if ov.get("type") in ("counter", "height") else None
        if v.get("type") == "PHYSICS_DIAGRAM":
            d = {"kind": "diagram", "diagram": v["diagram"], "params": {k: x for k, x in (v.get("params") or {}).items() if x},
                 "subject": v["diagram"].replace("_", " "), "overlay": overlay}
            if v.get("photo_id") in by_id:  # the real thing, dimmed behind the diagram
                bg = by_id[v["photo_id"]]
                (out / f"b{i + 1}.jpg").write_bytes(bg["data"])
                d.update(src=f"trend/b{i + 1}.jpg", credit=bg["credit"], url=bg["url"])
            vis.append(d)
            continue
        if v.get("type") == "MECHANISM" and v.get("mech_id"):
            d = {"kind": "mech", "mech": v["mech_id"], "subject": (v.get("mechanism") or {}).get("subject", "mechanism cutaway"),
                 "overlay": None}
            if v.get("photo_id") in by_id:  # the real thing as an inset
                ph = by_id[v["photo_id"]]
                (out / f"b{i + 1}.jpg").write_bytes(ph["data"])
                d.update(src=f"trend/b{i + 1}.jpg", credit=ph["credit"], url=ph["url"])
            vis.append(d)
            continue
        p = by_id[v["photo_id"]]
        name = f"b{i + 1}.jpg"
        (out / name).write_bytes(p["data"])
        standin = not p.get("exact", True)
        w, h = _size(p["data"])
        item = {"kind": "photo", "src": f"trend/{name}", "subject": p["caption"], "url": p["url"], "credit": p["credit"],
                "label": standin_label(p) if standin else p.get("label", ""), "standin": standin,
                "motion": v.get("motion", "push"), "overlay": overlay, "w": w, "h": h}
        cos = [{"box": (boxes or {}).get((i, k)), "word": c["word"], "label": c["label"]} for k, c in enumerate(v.get("callouts") or [])]
        cos = [c for c in cos if c["box"]]
        if cos:
            item["callouts"] = cos
        fo = v.get("focus") or {}
        box = (boxes or {}).get(i)
        if fo.get("part") and box:
            item["focus"] = {"box": box, "word": fo["word"], "label": fo["part"].upper()[:34]}
        sw = v.get("switch") or {}
        if sw.get("photo_id") in by_id and sw.get("at_word"):
            p2 = by_id[sw["photo_id"]]
            n2 = f"b{i + 1}-then.jpg"
            (out / n2).write_bytes(p2["data"])
            w2, h2 = _size(p2["data"])
            st2 = not p2.get("exact", True)
            item["then"] = {"src": f"trend/{n2}", "kind": "photo", "motion": "push", "at_word": sw["at_word"], "w": w2, "h": h2,
                            "label": standin_label(p2) if st2 else p2.get("label", ""), "credit": p2["credit"]}
        vis.append(item)
    return vis


def _size(data: bytes) -> tuple[int, int]:
    from PIL import Image
    import io
    return Image.open(io.BytesIO(data)).size


VOICE = {"engine": "gemini", "model": "gemini-3.8-flash-tts", "voice": "Charon",
         "style": ("A natural, warm British documentary narrator telling a friend something fascinating. Conversational and "
                   "curious, never announcer-like or robotic: real breaths, natural rises and falls, small emphasis on the key "
                   "word of each sentence, a brisk, energetic pace (about 3 words a second, like a great Shorts narrator), sentences flowing straight into each other with no long gaps."),
         # used automatically if the Gemini voice is unavailable
         "fallback_design": ("A calm, measured British man in his late thirties, documentary narrator. Low, warm, clear voice, "
                             "steady and confident, brisk energetic pace with no long pauses, serious but intriguing.")}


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
            "illustrative": (vis or {}).get("kind") in ("diagram", "trace", "mech") or bool(b["illustrative"] and (vis or {}).get("kind") != "photo"), "pad_before": 0.0 if i == 0 else 0.12, "pad_after": 0.9 if i == n - 1 else 0.22,
            "props": {"index": i, "total": n, "year": b["year"], "tag": b["tag"], "red": b["red"],
                      # photo labels come from the verified picture check, never from the script
                      "label": (vis.get("label") if vis.get("kind") == "photo" else b["label"]) or "",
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
            "cover": plan["cover"], "image_credits": list(dict.fromkeys([v["credit"] for v in visuals if v.get("credit")]
                                                   + [v["then"]["credit"] for v in visuals if v.get("then", {}).get("credit")]))}
    (folder / "metadata.yml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
