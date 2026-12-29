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

from . import blocks, llm

PLAN_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["topic", "question", "answer", "title", "description", "tags", "sources", "claims", "beats", "cover"],
    "properties": {
        "topic": {"type": "string"},
        "question": {"type": "string"},
        "answer": {"type": "string"},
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
            "required": ["role", "serves", "narration", "claims", "year", "tag", "label", "red", "illustrative", "full_colour", "visual"],
            "properties": {
                "role": {"type": "string", "enum": ["hook", "context", "explanation", "evidence", "revelation"]},
                "serves": {"type": "string"}, "full_colour": {"type": "boolean"},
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
   something"), LIMITED by the editorial rules (owner 2026-12-20): use 1 or 2 MECHANISM beats (never beat 1) ONLY when
   the central question is about how a thing works and the cutaway is part of the answer. A Short whose question is
   about history, colour, names, origins or why people do something has NO mechanism beat: an unrelated cutaway is
   exactly the scene rule 6 removes. That beat is drawn as a precise moving cutaway of the real mechanism (built and physics-checked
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
2c. ANIMATION THAT DEMONSTRATES (owner 2026-12-18 "true photos + animations", limited 2026-12-20 by editorial rule 6):
   at least 1 beat animates the explanation, and only where the animation shows the very point being said (never to
   fill a quota, never decoration), using any of:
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
EDITORIAL RULES (owner 2026-12-20, apply BEFORE everything else; a script that breaks one is rejected before render):
E1. ONE CENTRAL QUESTION: set 'question' = the single question this Short answers (plain words, ending '?'), and
    'answer' = the answer in one or two sentences, exactly as the video gives it. The hook poses this question (or a
    surprise that makes the viewer ask it). Title and cover promise this question, nothing else.
E2. EVERY BEAT SERVES THE QUESTION: for each beat set 'serves' = one sentence on how this beat moves the viewer closer
    to the answer. If you cannot write that sentence, delete the beat. No side facts, no "fun extras".
E3. NARRATIVE ARC: each beat has a role, in this order: hook (beat 1 only) -> context (what you need to know first)
    -> explanation (the reason / cause) -> evidence (the proof: a record, a measurement, a document, a real example)
    -> revelation (the last beat: states the answer clearly, then echoes the hook so the Short loops). Explanation and
    evidence beats may alternate; all five roles must appear.
E4. EXPLAIN WHY, NOT JUST WHAT: give the historical or scientific REASON behind each fact (because ..., so ...,
    which meant ...). A list of facts with no cause joining them fails.
E5. HISTORY MUST BE VERIFIED: every date, first, inventor, origin or 'it was named after' claim needs an authoritative
    source (museum, archive, university, peer-reviewed history, official body, standards body). Popular myths and
    trivia-site origins are left out unless a source of that kind confirms them.
E6. NO UNRELATED SCENES: no mechanical explanation, animation or decorative scene that does not help answer the
    question. A how-it-works cutaway only when the question is about how something works.
E7. THE PICTURE DEMONSTRATES THE WORDS: each beat's picture shows exactly what that beat says. Photos are normally
    shown in the channel's sepia grade; set full_colour = true on every beat whose narration or point involves
    colour (a colour, a dye, paint, a flag, light, ripeness, a warning colour...) or where colour is how the viewer
    sees the point. Otherwise false.
E8. NO GAPS: never make the viewer infer a missing step. If B follows from A, say why. Read the script as a viewer who
    knows nothing: every 'so', 'that is why' and 'which is how' must be earned by what came before.
    Plan this BEFORE you write: list the chain of reasons from the question to the answer (A happens because B, B
    because C) and research a source for every link. WHERE THE CHAIN STOPS: at a plain, sourced property of the world
    that a 12-year-old accepts when told ("a ball has the least surface of any shape", "bright light dazzles eyes set
    for the dark"). State it as a full sentence and stop; its own deeper cause is another video. If the chain needs more
    than three links, ask a narrower question: 'how' and 'what for' questions close, 'why does nature' ones rarely do.
    One link per beat, in order; cut dates, names and figures that are not a link in the chain.
    Then check each scene: with the sound off, does something in it DO what the sentence says?
E9. The revelation answers the opening question clearly and accurately, in words a muted viewer can read in the
    captions. A Short that ends without answering its question is not finished.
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

CUTAWAYS = False  # AI-written mechanism cutaways cost $1-2 each: off since 2026-12-21 (owner: much cheaper)
NO_CUTAWAYS = """
BUDGET RULE (owner 2026-12-21, overrides every mention of MECHANISM above): MECHANISM beats are NOT available. Never use
visual.type MECHANISM. Show a process with callouts or focus on a real photo, a switch between two photos, or a
steps / compare / timeline diagram over the photo of the real thing. If a point can only be shown by a cutaway, choose a
central question that these pictures can answer instead."""


LOOK = "photos"  # "blocks" = the blocky 3D look (trend/blocks.py), set by the run from trend.style


def is3d() -> bool:
    return LOOK == "blocks"


def style() -> str:
    if is3d():
        return blocks.style(STYLE)
    return STYLE + ("" if CUTAWAYS else NO_CUTAWAYS)


def plan_schema() -> dict:
    return blocks.schema(PLAN_SCHEMA) if is3d() else PLAN_SCHEMA


def _lib_block(lib: list[dict]) -> str:
    return "" if is3d() else "PICTURE LIBRARY (the only photos allowed):\n" + library_text(lib) + "\n\n"


def _script(plan: dict) -> str:
    return json.dumps(blocks.bare(plan) if is3d() else plan, ensure_ascii=False)


def _done(plan: dict) -> dict:
    return blocks.tidy(blocks.fill(plan)) if is3d() else plan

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
    system = ("You write accurate, gripping animated explainer Shorts for the channel 'What Hides Inside'.\n" + style() + "\n" + ACCURACY)
    prompt = (f"Today is {now:%d %B %Y}. Today's most-viewed video is about: {item['topic']}\n"
              f"Why it is trending: {item['why_trending']}\nSuggested angle: {item['angle']}\n"
              + ("Research the story and write the Short as JSON, one 3D scene per beat." if is3d() else
                 f"PICTURE LIBRARY (verified real photos you may use):\n{library_text(lib)}\n"
                 "Research the story and write the Short as JSON, built around these pictures."))
    if feedback:
        prompt += "\n\nA fact-checker rejected the previous draft. Fix every point (drop any claim you cannot source):\n" + feedback
    return _done(llm.ask(system, prompt, plan_schema(), search=4, fetch=2, effort="medium", max_tokens=32000, label="script"))


def factcheck(plan: dict) -> dict:
    system = ("You are an independent fact-checker. You did not write this script. Open the cited sources (web_fetch) "
              "and search when needed. A claim is 'supported' only if a cited source says it; 'qualified' if true with "
              "the qualifier the narration already gives; otherwise 'unsupported'. A claim whose only sources are blogs, recipe or "
              "restaurant sites, shops, content farms, Baidu Baike or social posts is 'unsupported'. HISTORICAL claims (dates, "
              "firsts, inventors, origins, how something got its name) need an authoritative source: a museum, archive, "
              "university, peer-reviewed history, official or standards body, or a major reference work; a claim backed only "
              "by Wikipedia, trivia or listicle sites is 'unsupported', and so is a well-known myth the better sources "
              "dispute. Also list any narration sentence that "
              "states a NEW fact not covered by a claim. Rhetorical questions, the hook question, and closing lines that "
              "only restate facts already covered by claims are not unsourced. Judge substance, not wording: a claim "
              "phrased a little differently from the source is fine if the meaning matches. ok = no unsupported claims "
              "and no unsourced sentences.")
    body = {"sources": plan["sources"], "claims": plan["claims"], "narration": [b["narration"] for b in plan["beats"]],
            "title": plan["title"], "cover": plan["cover"], "question": plan.get("question", ""), "answer": plan.get("answer", "")}
    return llm.ask(system, json.dumps(body, ensure_ascii=False), CHECK_SCHEMA, search=2,
                   fetch=min(8, len(plan["sources"]) + 1), effort="medium", max_tokens=16000, label="fact-check")


def revise(plan: dict, feedback: str, lib: list[dict], sources: bool = False) -> dict:
    """Fix only what the fact-checker flagged (cheaper and safer than a full rewrite): reword a claim to what its
    source says, or drop the claim and its sentence/beat. No new claims. sources=True: it may look up an authoritative
    source for a flagged claim (25 Dec 2026: a true claim with a weak source could only be dropped, and the script died)."""
    system = ("You edit a fact-checked Shorts script. Change ONLY what the fact-checker flagged: reword the flagged claim "
              "to exactly what its source supports, or remove that claim and the narration that states it (drop a whole "
              "beat if needed, keeping 6-9 beats and the hook). Do not add new facts or claims"
              + (". A flagged claim whose source is weak or missing: first cite a listed source that says it, else search for an "
                 "authoritative one and add it to 'sources'; if none says it, reword or remove the claim. Never cite a source you have not seen say it. "
                 if sources else " or sources. ") + "Keep every other "
              "field identical. Return the full corrected script as JSON.\n" + style() + ("\n" + ACCURACY if sources else ""))
    prompt = _lib_block(lib) + "Script:\n" + _script(plan) + "\n\nProblems to fix:\n" + feedback
    return _done(llm.ask(system, prompt, plan_schema(), search=2 if sources else 0, fetch=1 if sources else 0, effort="medium",
                         max_tokens=32000, label="source fix" if sources else "script fix"))


RESTAGE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["scenes"], "properties": {
    "scenes": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["scene", "visual"],
                                           "properties": {"scene": {"type": "integer"}, "visual": blocks.VISUAL}}}}}


def restage(plan: dict, bad: list[int], problems: str) -> dict | None:
    """New 3D scenes for the beats (1-based) the final picture review failed; the words stay exactly as approved.
    Cutting them instead took the explanation out of the 25 Dec 2026 Short. None = no usable new scenes."""
    system = ("You restage scenes of a blocky 3D Short. The narration is final: never change it. Give a new visual for each scene "
              "listed, and only those. Fix what the reviewer saw: keep the main subject large, in front and unobstructed, use fewer actors "
              "with clear space between them, and make the scene act out its sentence. You may use the script's own models but "
              "not add new ones.\n" + blocks.RULES + blocks.OVERRIDES)
    r = llm.ask(system, "Script:\n" + _script(plan) + f"\n\nScenes to restage: {bad}\nWhat the reviewer saw:\n" + problems,
                RESTAGE_SCHEMA, effort="medium", max_tokens=12000, label="restage")
    new = {x["scene"]: x["visual"] for x in r["scenes"]}
    if set(new) != set(bad):
        return None
    out = {**plan, "beats": [{**b, "visual": new.get(k + 1, b["visual"])} for k, b in enumerate(plan["beats"])]}
    blocks.tidy(out)
    return None if blocks.lint(out) else out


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
            errs.append("the last sentence must echo the hook's key words so the Short loops back to its start: "
                        "put at least one of these words in it: " + ", ".join(sorted(cw(first))))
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
    if is3d():
        return errs + blocks.lint(plan) + editorial_lint(plan)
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
    if mechs and not CUTAWAYS:
        errs.append(f"beat {mechs[0] + 1}: MECHANISM is not available; use callouts, focus, a switch or a steps diagram")
    if len(mechs) > 2:
        errs.append(f"{len(mechs)} MECHANISM beats (at most 2, and only when the question is how something works)")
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
    if lib_ids is not None and animated < 1:
        errs.append("no animated beat: at least 1 beat needs callouts, a focus, a diagram or a cutaway that shows the point")
    errs += editorial_lint(plan)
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


ROLE_ORDER = {"hook": 0, "context": 1, "explanation": 2, "evidence": 2, "revelation": 3}
_COLOUR = re.compile(r"\b(colou?rs?|colou?red|colou?ring|hues?|pigments?|dyes?|dyed|paints?|painted|tints?|shades? of|"
                     r"rainbow|red|blue|green|yellow|orange|purple|violet|pink|scarlet|crimson|indigo|turquoise|magenta|"
                     r"ochre|gold|golden|silver)\b", re.I)


def colour_beat(narration: str) -> bool:
    """A beat whose point involves colour must be shown in full colour (editorial rule 7)."""
    words = _COLOUR.findall(narration)
    generic = {w.lower() for w in words} & {"colour", "colours", "color", "colors", "coloured", "colored", "colouring",
                                             "coloring", "hue", "hues", "pigment", "pigments", "dye", "dyes", "dyed",
                                             "rainbow", "tint", "tints"}
    return bool(generic) or len(words) >= 2


def auto_colour(plan: dict) -> None:
    """Beats that talk about colour get full colour without a model round trip (editorial rule 7)."""
    for b in plan.get("beats") or []:
        if colour_beat(b.get("narration", "")):
            b["full_colour"] = True


def editorial_lint(plan: dict) -> list[str]:
    """Owner's editorial rules (2026-12-20), the parts code can check: one central question, every beat says how it
    serves it, a hook -> context -> explanation/evidence -> revelation arc, full colour where colour is the point."""
    errs = []
    q = (plan.get("question") or "").strip()
    if not q.endswith("?") or len(q.split()) < 3:
        errs.append("set 'question': the one central question this Short answers, ending with '?'")
    if len((plan.get("answer") or "").split()) < 5:
        errs.append("set 'answer': the answer the video gives, in one or two full sentences")
    beats = plan.get("beats") or []
    roles = [b.get("role", "") for b in beats]
    if beats:
        if roles[0] != "hook" or roles.count("hook") != 1:
            errs.append("beat 1, and only beat 1, has role 'hook'")
        if roles[-1] != "revelation":
            errs.append("the last beat must be the 'revelation' that answers the question")
        for need in ("context", "explanation", "evidence"):
            if need not in roles:
                errs.append(f"no '{need}' beat: the arc is hook -> context -> explanation -> evidence -> revelation")
        order = [ROLE_ORDER.get(r, -1) for r in roles]
        if any(b < a for a, b in zip(order, order[1:])):
            errs.append("beat roles out of order (" + " -> ".join(roles) + "): hook, context, explanation/evidence, revelation")
    for i, b in enumerate(beats):
        if len((b.get("serves") or "").split()) < 4:
            errs.append(f"beat {i + 1}: 'serves' must say how this beat helps answer the question (or drop the beat)")
        if colour_beat(b.get("narration", "")) and not b.get("full_colour") and (b.get("visual") or {}).get("type") != "MECHANISM":
            errs.append(f"beat {i + 1} talks about colour: set full_colour true so its picture is shown in colour")
    return errs


EDITORIAL_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["question_clear", "answered", "answer_sentence", "beats", "missing_links", "unexplained_facts", "ok", "problems"],
    "properties": {
        "question_clear": {"type": "boolean"}, "answered": {"type": "boolean"}, "answer_sentence": {"type": "string"},
        "beats": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                  "required": ["beat", "serves_question", "off_topic_or_decorative", "needs_inference", "picture_demonstrates",
                               "colour_needed", "note"],
                  "properties": {"beat": {"type": "integer"}, "serves_question": {"type": "boolean"},
                                 "off_topic_or_decorative": {"type": "boolean"}, "needs_inference": {"type": "boolean"},
                                 "picture_demonstrates": {"type": "boolean"}, "colour_needed": {"type": "boolean"},
                                 "note": {"type": "string"}}}},
        "missing_links": {"type": "array", "items": {"type": "string"}},
        "unexplained_facts": {"type": "array", "items": {"type": "string"}},
        "ok": {"type": "boolean"}, "problems": {"type": "array", "items": {"type": "string"}}},
}

EDITORIAL_REVIEW = """You are an independent editor for an educational documentary Short. You did not write it. Judge it
strictly against these rules, as a viewer who knows nothing about the topic:
1. One central question (given). Is it clear, and does the video answer it clearly and accurately by the end?
   answer_sentence = quote the narration sentence(s) that answer it ('' if none do).
2. Every beat must contribute directly to answering that question. A side fact, a fun extra, a mechanism or animation
   that explains something other than the question, or a decorative scene = off_topic_or_decorative.
3. The arc must be coherent: hook, context, explanation, evidence, revelation.
4. Facts must come with their historical or scientific reason. List in unexplained_facts any fact that is stated
   without the why the question needs (a bare list of facts fails).
6. Unrelated mechanical explanations, animations and decorative scenes must be removed.
7. The picture must demonstrate the narration at that moment (picture_demonstrates). If the beat is about colour, the
   picture must be in full colour (colour_needed = true when colour matters to the point; the plan says whether it is
   shown in full colour or in the channel's sepia grade).
9. Reject any script that requires the viewer to infer a missing logical connection: list each gap in missing_links
   ('says X, then Y, but never says why X leads to Y'), and mark that beat needs_inference.
10. ok only when the question is clear and answered, every beat serves it, nothing needs inference, nothing is
   decorative, no fact lacks its reason and every picture demonstrates its words. Be strict but fair: a short
   video cannot say everything, so judge only what THIS question needs. List problems plainly, naming the beat."""


# 25-29 Dec 2026: each reason the writer supplied was itself sent back as a "fact without its reason" (why is a drop
# round? least surface. why does a ball have the least surface? ...), so no script could ever finish.
WHERE_WHY_STOPS = """
WHERE THE CHAIN OF REASONS STOPS (how to judge rules 4 and 9):
- A gap is a step the viewer needs in order to follow the answer to the CENTRAL question and that the script never says.
  The test: could a viewer who believes every sentence still not see why the answer follows? Then it is a gap: report it.
- A reason the script gives is an answer, not a new fact in need of its own reason. Do not ask for the cause of a cause:
  a plain property of the world ("a ball has the least surface of any shape", "bright light dazzles eyes set for the
  dark") closes the chain once it is stated.
- The hook asks and the revelation repeats: neither owes a reason the beats between them already gave. A step said in
  the beat just before or just after is said.
- Still report: two sentences that do not join, a 'so' or 'that is why' nothing earned, the central claim resting only on
  "experts say", a term the answer depends on that is never put in plain words, and side facts."""


SECOND_LOOK = """
THIS IS A SECOND LOOK at a script you reviewed before. 'previous_problems' is what you asked for then ('' = you approved
it, and it was edited afterwards). Every rule above still applies in full. First check that each earlier problem is
really solved, then judge the beats marked changed = true and how they join their neighbours. Hold the same standard as
last time: a beat marked changed = false that you did not object to then stays accepted, unless the edits around it have
opened a gap or made it untrue."""


def _beat_key(b: dict) -> str:
    return json.dumps([b.get("narration"), b.get("visual")], sort_keys=True, ensure_ascii=False)


def editorial_review(plan: dict, lib: list[dict], before: dict | None = None, problems: str = "") -> dict:
    """Independent editorial review before render (owner rules 2026-12-20). Text-only, no tools: the fact-check
    already verifies the sources; this pass judges question, structure, logic and picture fit.
    before = the version the editor saw last time and problems = what it asked for, so that it checks its own requests
    instead of starting afresh with new ones (21-23 Dec 2026: every script was rejected three times that way)."""
    by_id = {p["id"]: p for p in lib}
    beats = []
    for k, b in enumerate(plan["beats"]):
        v = b["visual"]
        if is3d():
            pic = blocks.describe(v)
        elif v.get("type") == "MECHANISM":
            m = v.get("mechanism") or {}
            pic = f"moving technical cutaway of {m.get('subject')} (" + "; ".join(f"on '{x['word']}': {x['happens']}" for x in m.get("sequence") or []) + ")"
        elif v.get("type") == "PHYSICS_DIAGRAM":
            bg = by_id.get(v.get("photo_id"))
            pic = f"animated diagram '{v.get('diagram')}' {v.get('params')}" + (f" over a dimmed photo: {bg['caption']}" if bg else "")
        else:
            ph = by_id.get(v.get("photo_id"))
            pic = "photo: " + (ph["caption"] if ph else "unknown")
            sw = by_id.get((v.get("switch") or {}).get("photo_id"))
            if sw:
                pic += f"; cuts on '{v['switch']['at_word']}' to photo: {sw['caption']}"
            if v.get("callouts"):
                pic += "; pins: " + ", ".join(f"{c['label']} on '{c['word']}'" for c in v["callouts"])
        pic += ". Shown in FULL COLOUR." if b.get("full_colour") else ". Shown in the channel's sepia/grayscale grade."
        beats.append({"beat": k + 1, "role": b.get("role"), "narration": b["narration"], "writer_says_it_serves": b.get("serves"),
                      "picture": pic, "claims": b["claims"]})
    body = {"central_question": plan.get("question"), "intended_answer": plan.get("answer"), "title": plan["title"],
            "beats": beats, "claims": [{"id": c["id"], "narration": c["narration"], "support": c["support"]} for c in plan["claims"]]}
    if before:
        # a new question puts every beat back under review
        seen = {_beat_key(b) for b in before["beats"]} if before.get("question") == plan.get("question") else set()
        for shown, b in zip(beats, plan["beats"]):
            shown["changed"] = _beat_key(b) not in seen
        body["previous_problems"] = problems
    system = EDITORIAL_REVIEW + WHERE_WHY_STOPS + (blocks.EDITOR if is3d() else "") + (SECOND_LOOK if before else "")
    for attempt in range(2):
        try:
            r = llm.ask(system, json.dumps(body, ensure_ascii=False), EDITORIAL_SCHEMA, effort="medium",
                        max_tokens=16000, label="editorial review")
            break
        except (llm.BudgetExceeded, llm.Refused):
            raise
        except Exception as e:  # noqa: BLE001 - no review, no render
            print(f"  editorial review try {attempt + 1} failed: {type(e).__name__}: {str(e)[:300]}", flush=True)
            # an unreadable answer says nothing about the script: ask once more before it counts as a rejection
            if attempt == 0 and isinstance(e, ValueError):
                continue
            return {"ok": False, "unavailable": True, "problems": [f"editorial review unavailable: {type(e).__name__}: {str(e)[:120]}"], "beats": []}
    # do not trust the model's own 'ok' alone: every rule must hold
    bad_beats = [x for x in r.get("beats", []) if not x.get("serves_question") or x.get("off_topic_or_decorative")
                 or x.get("needs_inference") or not x.get("picture_demonstrates")]
    r["ok"] = bool(r.get("ok") and r.get("question_clear") and r.get("answered") and not bad_beats
                   and not r.get("missing_links") and not r.get("unexplained_facts"))
    return r


def apply_colour(plan: dict, review: dict) -> list[int]:
    """Beats the editor says need colour are switched to full colour (a free, safe fix). Returns their numbers."""
    fixed = []
    for x in review.get("beats", []):
        n = int(x.get("beat", 0))
        if x.get("colour_needed") and 0 < n <= len(plan["beats"]) and not plan["beats"][n - 1].get("full_colour"):
            plan["beats"][n - 1]["full_colour"] = True
            fixed.append(n)
    return fixed


def editorial_feedback(r: dict) -> str:
    out = list(r.get("problems", []))
    if not r.get("answered"):
        out.append("The video does not clearly answer its central question: the revelation beat must state the answer.")
    out += [f"Missing logical link: {m}" for m in r.get("missing_links", [])]
    out += [f"Fact without its reason: {m}" for m in r.get("unexplained_facts", [])]
    for x in r.get("beats", []):
        why = [w for w, bad in (("does not serve the question", not x.get("serves_question")),
                                ("off-topic or decorative", x.get("off_topic_or_decorative")),
                                ("needs the viewer to infer a step", x.get("needs_inference")),
                                ("picture does not demonstrate the words", not x.get("picture_demonstrates"))) if bad]
        if why:
            out.append(f"Beat {x.get('beat')}: " + ", ".join(why) + (f" ({x.get('note')})" if x.get("note") else ""))
    return "\n".join(dict.fromkeys(out))


def needs_a_reason(review: dict) -> bool:
    """Does the editor miss a reason or a step (which may need looking up), or only better pictures and cuts?"""
    return bool(review.get("missing_links") or review.get("unexplained_facts") or not review.get("answered")
                or any(x.get("needs_inference") for x in review.get("beats", [])))


NO_LOOKUP = ("MISSING REASONS: use only the script's claims (their 'support' text). You cannot look anything up now, so add "
             "no new facts, claims or sources. If the claims do not give a reason the editor asked for, delete the sentence that "
             "raises it, or narrow 'question', 'answer', title and hook together to what the claims do explain.\n")


def edit_for_editorial(plan: dict, feedback: str, lib: list[dict], lookup: bool = True) -> dict:
    """Fix what the editor flagged: reword narration to supply the missing 'why' and logical links, reorder beats into
    the arc, drop beats that do not serve the question, change pictures. A missing reason that is not in the claims may
    be looked up and added with its source (without that the editor's request could not be met); the fact-check runs
    afterwards on the result. lookup=False: work from the claims alone, at about a third of the price (searching is most
    of the cost of an edit)."""
    system = ("You edit an educational Shorts script to pass an editorial review. Fix every problem listed: supply each "
              "missing logical link and each missing 'why', reorder beats into hook -> context -> explanation/evidence -> revelation, delete beats or scenes that do "
              "not serve the central question (including unrelated mechanism cutaways and decorative animations), change a "
              "beat's picture so it demonstrates its words, and make the last beat state the answer clearly. You may sharpen "
              "'question' and 'answer'. Drop any claim whose beat you delete.\n"
              + ("MISSING REASONS: use the script's claims (their 'support' text) first. If the reason is not there, look it up "
              "and add it as a new claim with its source, under the ACCURACY rules below; never write a reason you have not "
              "sourced. Add new facts only for a reason the editor asked for. If no good source gives it, narrow the "
              "question so that it is no longer needed.\n" if lookup else NO_LOOKUP) +
              "ROOM: the word limits still hold, so say the reason in a few plain words ('because ...') and cut a weaker "
              "detail (a date, a name, a figure) to make space. Leave beats the editor did not mention exactly as they are, "
              "unless a neighbour's change breaks the link. Keep every structural rule below. Return the full script as "
              "JSON.\n" + style() + ("\n" + ACCURACY if lookup else ""))
    prompt = _lib_block(lib) + "Script:\n" + _script(plan) + "\n\nEditorial problems to fix:\n" + feedback
    return _done(llm.ask(system, prompt, plan_schema(), search=2 if lookup else 0, fetch=0, effort="medium",
                         max_tokens=32000, label="editorial fix"))


def visuals_from(plan: dict, lib: list[dict], out: Path, boxes: dict | None = None) -> list[dict]:
    """Episode visuals: library photos (written to the runner) or diagrams. Labels come from the plan."""
    if is3d():
        return blocks.visuals_from(plan)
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
            if b.get("full_colour"):
                d["colour"] = True
            vis.append(d)
            continue
        if v.get("type") == "MECHANISM" and v.get("mech_id"):
            d = {"kind": "mech", "mech": v["mech_id"], "subject": (v.get("mechanism") or {}).get("subject", "mechanism cutaway"),
                 "overlay": None}
            if v.get("photo_id") in by_id:  # the real thing as an inset
                ph = by_id[v["photo_id"]]
                (out / f"b{i + 1}.jpg").write_bytes(ph["data"])
                d.update(src=f"trend/b{i + 1}.jpg", credit=ph["credit"], url=ph["url"])
            if b.get("full_colour"):
                d["colour"] = True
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
        if b.get("full_colour"):
            item["colour"] = True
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
            "id": f"b{i + 1}", "component": "Blocks3D" if (vis or {}).get("kind") == "blocks" else "Dossier", "narration": spoken(b["narration"]), "claims": b["claims"],
            "illustrative": (vis or {}).get("kind") in ("diagram", "trace", "mech", "blocks") or bool(b["illustrative"] and (vis or {}).get("kind") != "photo"), "pad_before": 0.0 if i == 0 else 0.12, "pad_after": 0.9 if i == n - 1 else 0.22,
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
