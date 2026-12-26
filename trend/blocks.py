"""Blocky 3D look for the daily trend Shorts (owner 2026-12-21: "switch to 3D", and posts must stay cheap).

The writer never writes 3D code: each beat is a short scene list (a place, up to four ready-made models with one action
each, labels, arrows, a number) drawn by animation/src/scenes/blocks. If a story needs something the set does not have,
the script may describe up to three simple models of its own as a handful of coloured blocks. No photos, no paid video,
no picture library. On with `trend.style: blocks` in config/studio.yml.
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

VOCAB = json.loads((Path(__file__).with_name("blocks_vocab.json")).read_text(encoding="utf-8"))
MODELS, PLACES, SLOTS, SIZES = (VOCAB[k] for k in ("models", "places", "slots", "sizes"))
ALL = {m for g in MODELS.values() for m in g}
CAMERAS = ["push", "pull", "orbit", "top", "low", "track_left", "track_right", "close"]
EFFECTS = ["none", "rain", "snow", "bubbles", "smoke", "sparks", "dust", "leaves", "confetti"]
TIMES = ["day", "sunset", "night"]
ACTIONS = ["idle", "walk", "run", "fly", "swim", "jump", "work", "push", "pull", "spin", "roll", "shake", "swing", "slide", "push_away",
           "fall_over", "sink", "lift_off", "appear", "drop", "rise", "grow", "shrink", "vanish"]
SHAPES = ["box", "cylinder", "wheel", "ball", "cone"]
WIDTH = {"tiny": .45, "small": .85, "medium": 1.22, "large": 2.0, "huge": 3.1}


def _obj(props: dict) -> dict:
    return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}


_S, _N, _I = {"type": "string"}, {"type": "number"}, {"type": "integer"}
VISUAL = _obj({
    "setting": {"type": "string", "enum": PLACES}, "time": {"type": "string", "enum": TIMES},
    "camera": {"type": "string", "enum": CAMERAS}, "effect": {"type": "string", "enum": EFFECTS},
    "actors": {"type": "array", "items": _obj({"model": _S, "colour": _S, "size": {"type": "string", "enum": SIZES},
                                                "at": {"type": "string", "enum": SLOTS}, "action": {"type": "string", "enum": ACTIONS}, "to": _S, "word": _S})},
    "labels": {"type": "array", "items": _obj({"actor": _I, "text": _S, "word": _S})},
    "arrows": {"type": "array", "items": _obj({"from": _I, "to": _I, "word": _S})},
    "number": _obj({"value": _S, "word": _S}),
})
CUSTOM = {"type": "array", "items": _obj({"name": _S, "blocks": {"type": "array", "items": _obj({
    "shape": {"type": "string", "enum": SHAPES}, "x": _N, "y": _N, "z": _N, "sx": _N, "sy": _N, "sz": _N, "colour": _S, "tilt": _N, "opacity": _N})}})}


def schema(base: dict) -> dict:
    """The photo plan's schema with 3D scenes instead of pictures."""
    s = copy.deepcopy(base)
    s["properties"]["models"] = CUSTOM
    s["required"] = [*s["required"], "models"]
    beat = s["properties"]["beats"]["items"]
    keep = {k: beat["properties"][k] for k in ("role", "serves", "narration", "claims", "red")}
    s["properties"]["beats"]["items"] = _obj({**keep, "visual": VISUAL})
    return s


def _names() -> str:
    return "\n".join(f"   {g}: {', '.join(v)}" for g, v in MODELS.items())


RULES = f"""- For each beat give: red (1-2 words from the beat's narration to highlight) and visual (the 3D scene).
VISUAL PLANNING RULES (3D, owner 2026-12-21): every beat is a blocky 3D animated scene, in full colour, built from a
ready-made set. There are no photos. The viewer must SEE the sentence happen: the thing that is named is in the scene, and
it does what the sentence says at the moment the word is spoken.
1. visual = {{setting, time, camera, effect, actors, labels, arrows, number}}.
   setting: {', '.join(PLACES)}. Use the place and era the sentence is about ('plain' = simple studio backdrop for objects).
   time: {', '.join(TIMES)}. effect: {', '.join(EFFECTS)}. camera: {', '.join(CAMERAS)} (vary it; 'close' for a detail, 'top' for a map-like view).
2. actors: 1-4 models, the main one first. model = a name from this set, or one of your own (rule 6):
{_names()}
   colour: '' keeps the model's own colour, or '#rrggbb' (use it when colour is the point). size: {', '.join(SIZES)}.
   at: {', '.join(SLOTS)}. The frame is TALL and narrow: one 'large' or 'huge' actor, or two 'medium', or up to four 'small' fit;
   never put two actors in the same place. Show relative size honestly (a mouse is smaller than a horse).
   action (starts when 'word' is spoken; '' = from the start): idle, walk/run/fly/swim (with 'to' = the place it moves to),
   work (busy arms), push, pull, jump, spin, roll, shake, swing, slide (with 'to'), push_away (with 'to'), fall_over, sink,
   lift_off, appear, drop (falls in), rise (comes up out of the ground), grow, shrink, vanish.
   to: a place from the 'at' list, or ''. word: ONE word spoken in this beat, or ''.
   appear, drop, rise and grow keep the actor hidden until its word: use them so things arrive as they are named.
3. labels: 0-2 {{actor: its position in the list from 0, text: 1-3 words, word: a word spoken in this beat}}. Name the thing that matters.
   arrows: 0-2 {{from, to: actor positions, word}} for what goes where or what causes what. number: a number SPOKEN in this beat
   with its unit, e.g. {{value: '1939', word: '1939'}}; else both ''.
4. The hook scene (beat 1) is striking from the very first frame: its main actor is already there (no appear/drop/rise/grow).
   Change the setting, the actors or the camera on every beat; never repeat the same scene.
5. HONEST PICTURES: these are illustrations. Never build a real, named, living person, a logo or a flag you cannot draw exactly.
   Do not show anything the sentence and sources do not support. If the set cannot show a point, say the point another way.
6. models: up to 3 models of your own, only for something central that the set lacks. Each {{name: lower_case_word, blocks: 4-24 blocks}};
   block = {{shape: {'/'.join(SHAPES)}, x, y, z = its centre, sx, sy, sz = its size, colour '#rrggbb', tilt in degrees (usually 0), opacity 1
   (0.3 = see-through, for showing the inside of something)}}. y is up, the model stands on y = 0, x = left-right (its front faces
   +x), z = depth; keep it within about 3 units. Build the recognisable shape and colours of the real thing. Else models = []."""

OVERRIDES = """
3D NOTES (override anything above about photos, pictures, sepia or MECHANISM): there is no picture library and nothing is shown
in sepia. "The picture demonstrates the words" means the 3D scene acts out the sentence. How something works may be shown with
actors, arrows, see-through models of your own and one step per beat."""


def style(base: str) -> str:
    """The shared writing + editorial rules, with the photo rules swapped for the 3D ones."""
    a, b = base.index("- For each beat give: year"), base.index("- cover: 2-3 short lines")
    return base[:a] + RULES + "\n" + base[b:] + OVERRIDES


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", (w or "").lower())


def lint(plan: dict) -> list[str]:
    errs: list[str] = []
    own = {m.get("name", ""): m.get("blocks") or [] for m in plan.get("models") or []}
    if len(own) > 3:
        errs.append(f"{len(own)} models of your own (at most 3)")
    hexa = re.compile(r"#[0-9a-fA-F]{6}")
    for n, bl in own.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]{1,30}", n) or n in ALL:
            errs.append(f"your model '{n}' needs a new lower_case name that is not already in the set")
        if not 4 <= len(bl) <= 24:
            errs.append(f"your model '{n}' has {len(bl)} blocks (want 4-24)")
        for k in bl:
            if not hexa.fullmatch(k.get("colour", "")):
                errs.append(f"your model '{n}': colour '{k.get('colour')}' must be #rrggbb")
                break
            if any(not 0.02 <= abs(k[s]) <= 6 for s in ("sx", "sy", "sz")) or any(abs(k[s]) > 6 for s in ("x", "y", "z")) or not 0.1 <= k.get("opacity", 1) <= 1:
                errs.append(f"your model '{n}': a block is out of range (sizes 0.02-6, positions within 6, opacity 0.1-1)")
                break
    seen = []
    for i, b in enumerate(plan["beats"]):
        v, w = b["visual"], {_norm(x) for x in b["narration"].split()}
        acts = v.get("actors") or []
        if not 1 <= len(acts) <= 4:
            errs.append(f"beat {i + 1}: {len(acts)} actors (want 1-4)")
        spots = [a["at"] for a in acts if a["action"] != "vanish"]
        if len(set(spots)) != len(spots):
            errs.append(f"beat {i + 1}: two actors start in the same place")
        front = sum(WIDTH[a["size"]] for a in acts if a["at"] in ("left", "center", "right"))
        if front > 3.6:
            errs.append(f"beat {i + 1}: the front row is too wide for the tall frame; use smaller sizes or move an actor back")
        for a in acts:
            if a["model"] not in ALL and a["model"] not in own:
                errs.append(f"beat {i + 1}: '{a['model']}' is not in the set; use a listed model or add your own")
            if a["colour"] and not hexa.fullmatch(a["colour"]):
                errs.append(f"beat {i + 1}: colour '{a['colour']}' must be '' or #rrggbb")
            if a["to"] and a["to"] not in SLOTS:
                errs.append(f"beat {i + 1}: 'to' must be a listed place or ''")
            if a["action"] in ("slide", "push_away") and not a["to"]:
                errs.append(f"beat {i + 1}: '{a['action']}' needs 'to'")
            if a["at"].startswith("off_") and not a["to"]:
                errs.append(f"beat {i + 1}: '{a['model']}' starts off screen and never comes in (set 'to')")
            if i == 0 and a is acts[0] and (a["action"] in ("appear", "drop", "rise", "grow") or a["at"].startswith("off_")):
                errs.append("beat 1: the main actor must already be in the first frame")
        for kind in ("labels", "arrows"):
            if len(v.get(kind) or []) > 2:
                errs.append(f"beat {i + 1}: at most 2 {kind}")
        words = [a["word"] for a in acts] + [x["word"] for x in (v.get("labels") or []) + (v.get("arrows") or [])] + [v["number"]["word"]]
        for x in words:
            if x and _norm(x) not in w:
                errs.append(f"beat {i + 1}: '{x}' is not one word spoken in that beat")
        for x in v.get("labels") or []:
            if not 0 <= x["actor"] < len(acts) or not 1 <= len(x["text"]) <= 24:
                errs.append(f"beat {i + 1}: label needs a valid actor and 1-24 characters")
        for x in v.get("arrows") or []:
            if x["from"] == x["to"] or not (0 <= x["from"] < len(acts) and 0 <= x["to"] < len(acts)):
                errs.append(f"beat {i + 1}: arrow needs two different actors")
        said = b["narration"].replace(",", "")
        shown = [v["number"]["value"]] + [x["text"] for x in v.get("labels") or []]
        for n in re.findall(r"\d+(?:\.\d+)?", " ".join(shown).replace(",", "")):
            if n not in re.findall(r"\d+(?:\.\d+)?", said):
                errs.append(f"beat {i + 1}: {n} is shown but not spoken in that beat")
        if len(v["number"]["value"]) > 16:
            errs.append(f"beat {i + 1}: number is too long (max 16 characters)")
        key = (v["setting"], v["camera"], tuple(sorted(a["model"] for a in acts)))
        if key in seen:
            errs.append(f"beat {i + 1} repeats an earlier scene: change the setting, actors or camera")
        seen.append(key)
    return errs


def tidy(plan: dict) -> dict:
    """Free fixes for slips that used to cost a whole script (26 Dec 2026: '6 is shown but not spoken' threw one away):
    a number on screen that is not spoken goes, and a cue word that is not spoken becomes 'from the start'."""
    for b in plan["beats"]:
        v, w = b["visual"], {_norm(x) for x in b["narration"].split()}
        said = set(re.findall(r"\d+(?:\.\d+)?", b["narration"].replace(",", "")))
        silent = lambda t: not set(re.findall(r"\d+(?:\.\d+)?", t.replace(",", ""))) <= said  # noqa: E731
        v["labels"] = [x for x in v.get("labels") or [] if not silent(x["text"])]
        if silent(v["number"]["value"]):
            v["number"] = {"value": "", "word": ""}
        for x in [*v["actors"], *v["labels"], *(v.get("arrows") or []), v["number"]]:
            if x["word"] and _norm(x["word"]) not in w:
                x["word"] = ""
    return plan


def describe(v: dict) -> str:
    """The scene in words, for the text-only editorial review and the final review."""
    a = v.get("actors") or []
    out = [f"animated blocky 3D scene, full colour, in: {v['setting']}, {v['time']}" + (f", {v['effect']}" if v["effect"] != "none" else "") + "."]
    for x in a:
        out.append(f"{x['size']} {x['model'].replace('_', ' ')}{' coloured ' + x['colour'] if x['colour'] else ''} at {x['at']}: {x['action']}"
                   + (f" to {x['to']}" if x["to"] else "") + (f" on '{x['word']}'" if x["word"] else "") + ";")
    out += [f"label '{x['text']}' on the {a[x['actor']]['model']};" for x in v.get("labels") or [] if 0 <= x["actor"] < len(a)]
    out += [f"arrow from {a[x['from']]['model']} to {a[x['to']]['model']};" for x in v.get("arrows") or [] if max(x["from"], x["to"]) < len(a)]
    if v["number"]["value"]:
        out.append(f"big number '{v['number']['value']}'.")
    return " ".join(out)


def fill(plan: dict) -> dict:
    """Fields the shared code expects from photo beats."""
    for b in plan["beats"]:
        for k, d in (("year", ""), ("tag", ""), ("label", ""), ("illustrative", True)):
            b.setdefault(k, d)
        b["full_colour"] = True
    return plan


def bare(plan: dict) -> dict:
    """The plan as the writer sees it (without the filled-in fields), for edits."""
    p = copy.deepcopy(plan)
    p["beats"] = [{k: b[k] for k in ("role", "serves", "narration", "claims", "red", "visual")} for b in p["beats"]]
    return p


def visuals_from(plan: dict) -> list[dict]:
    own = {m["name"]: m for m in plan.get("models") or []}
    out = []
    for b in plan["beats"]:
        v = b["visual"]
        out.append({"kind": "blocks", **copy.deepcopy(v), "subject": describe(v),
                    "models": [own[n] for n in dict.fromkeys(a["model"] for a in v["actors"]) if n in own]})
    return out


PICK = (" PICTURES (overrides everything above about photos): the Short is made of blocky 3D animated scenes, so free photos are NOT "
        "needed. Prefer stories whose explanation can be acted out with simple things: animals, people at work, vehicles, buildings, "
        "food, tools, weather, nature, space, history, everyday objects. ONE QUESTION: the angle is a single 'why' or 'how' question about "
        "one thing, answered in at most four short steps a child could follow, each of which can be acted out (e.g. 'Why do plane "
        "toilets have ashtrays?'). Turn a broad story into one such question, or mark it a poor pick: never an evolution, a history of "
        "something, a list, a comparison of eras or a how-to. Prefer a question that official bodies, universities, museums, "
        "manufacturers or major reference works answer. Avoid stories that depend on a real living person's face, a "
        "brand's logo, a film or game character, charts, or fine detail.")
EDITOR = (" PICTURES HERE ARE BLOCKY 3D ANIMATED ILLUSTRATIONS in full colour, never photos: picture_demonstrates = true when the "
          "scene shows the thing the sentence is about and acts out what it says, in simple block form. Do not ask for photos or fine "
          "detail; do reject a scene that shows something else, or only stands there while the sentence describes an action.")
FINAL = (
    "Every scene is a blocky 3D animated ILLUSTRATION (marked so on screen), not a photo; one still per scene is shown, taken late in "
    "the scene. For each scene: is the thing the narration talks about recognisable, and does the scene fit what is said (right kind of "
    "animal, object, place, era and colours)? Fail a scene when the subject is missing, cropped out, hidden or unrecognisable, when "
    "models overlap into a mess, when text on screen is unreadable, cut off or says something the narration does not, or when it would "
    "teach something false. Simple block shapes and a still pose are fine. The 'FACTS: ...' line cites the narration's source. "
    "ok = every scene passes and nothing is misleading. List problems plainly, naming the scene.")
