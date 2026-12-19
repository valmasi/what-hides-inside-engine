"""Mechanism cutaways: a precise, moving, physically checked animation of how the story's thing works.

Owner 2026-12-18: "enable /visualize skills when making the videos ... real moving animation with accuracy and
precision to explain something". The visualize skill (github.com/aaryan1524/visualize) builds interactive 3D web
lessons with an agent and a GPU browser, which cannot run unattended in this pipeline. Its method is built in here:

1. Physical grounding: a VERIFIED_ARCHITECTURE header (real layout, moving parts, load/flow path, canonical numbers,
   sources) written before any drawing, from the evidence ledger and, where needed, primary web sources.
2. One source of truth: a pure model(t, cues) that drives every moving part, with reference cases AND nearby wrong
   answers as unit tests (run with node on the runner).
3. Locked primitives: drawn only with the mechanism kit (animation/src/scenes/v3/mechkit.tsx), engineering-drawing
   conventions, accent colour only for forces/flow/contact, at most 2 callouts at once.
4. Rendered preview: the cutaway is rendered on its own with estimated word timings; stills at each step.
5. Independent blind verifier: a fresh reviewer that never sees the code checks the stills against the narration,
   the architecture and the real photo. Blockers -> targeted fix -> re-check, max 2 rounds. Still failing -> the beat
   falls back to a real photo (or is cut) and the report says so.
"""
from __future__ import annotations

import base64
import json
import re
import shutil
import subprocess
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parents[1]
ANIM = ROOT / "animation"
GEN = ANIM / "src" / "gen"
KIT = ANIM / "src" / "scenes" / "v3" / "mechkit.tsx"
EX_MODEL = ANIM / "src" / "gen_example" / "toggle.model.ts"
EX_COMP = ANIM / "src" / "gen_example" / "toggle.tsx"
OUT = ROOT / "build" / "trend" / "mech"

GEN_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["architecture", "model_ts", "tests", "component_tsx", "stills"],
    "properties": {
        "architecture": {"type": "string"},
        "model_ts": {"type": "string"},
        "tests": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                  "required": ["name", "t", "cues", "checks"],
                  "properties": {"name": {"type": "string"}, "t": {"type": "number"},
                                 "cues": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                          "required": ["word", "s"], "properties": {"word": {"type": "string"}, "s": {"type": "number"}}}},
                                 "checks": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                            "required": ["key", "min", "max"],
                                            "properties": {"key": {"type": "string"}, "min": {"type": "number"}, "max": {"type": "number"}}}}}}},
        "component_tsx": {"type": "string"},
        "stills": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                   "required": ["after_word", "expect"],
                   "properties": {"after_word": {"type": "string"}, "expect": {"type": "string"}}}},
    },
}

VERDICT = {"type": "object", "additionalProperties": False, "required": ["ok", "blockers", "notes"],
           "properties": {"ok": {"type": "boolean"}, "blockers": {"type": "array", "items": {"type": "string"}},
                          "notes": {"type": "string"}}}

RULES = """You build ONE precise, moving technical cutaway that shows how a real thing works, for a vertical documentary
Short. It must be physically accurate: a viewer with the sound off must see WHAT the parts are and HOW the mechanism
works, in the right order, at the moment the narrator says it.

Method (follow in order):
1. architecture: (plain text, no comment markers; it is added to the model file for you) the VERIFIED_ARCHITECTURE: the real object's layout seen in the chosen view (side section,
   top view...), each moving part and how it is constrained (pivot, slide, spring, gear mesh), the load / flow / signal
   path, the true relative proportions, and 3-5 canonical facts, each with its source (the story's checked facts and
   sources given below, the real photo, and well-established engineering knowledge you can name a source for:
   manufacturer datasheets, patents, standards, textbooks). If unsure of a detail, choose the
   simplest arrangement the sources support and say so. Never invent parts, numbers or behaviour.
2. model_ts: a pure TypeScript module `export function model(t: number, cues: Record<string, number>): Record<string, number>`
   (no imports, no side effects). Every moving quantity in the picture (angles, positions in plate px, 0..1 states such
   as contact or flow) comes from it. Cue keys are the spoken words given to you (lower case, as written in the
   sequence); read them with a fallback, e.g. cues["press"] ?? 0.6. Motion must follow real physics qualitatively:
   correct direction, order and coupling (meshing gears turn opposite ways at the tooth ratio; a spring shortens when
   compressed; current flows only through a closed circuit; fluid goes from high to low pressure...).
3. tests: 4-8 cases. Reference cases (the state just before and just after each cue) AND nearby wrong answers (e.g.
   'current is still 0 before the contacts close', 'the gear has NOT turned the wrong way'). Each check is a key of
   the model's output with an allowed [min, max].
4. component_tsx: the React component, `export default function Mech()`, drawn ONLY with the mechanism kit (imports
   allowed: "react", "../scenes/v3/mechkit", and "./ID.model" where ID is given). Use useMech() for t and cue(word,
   fallback); pass cue times into model(). Plate is 960 x 860 px (y down). Keep the top-right 270 x 210 px corner free
   (the real photo of the thing is shown there). Keep 30 px margins and the bottom 60 px for <Steps>. USE THE PLATE:
   the mechanism itself should span about 700-800 px wide or 550-650 px tall (scale your drawing up; a small drawing
   in a big empty plate is a failure). <Steps> labels: 2-4 stages, at most 12 characters each. Draw the real
   object's actual shape and proportions (from the architecture), section-cut solids hatched (cut), parts that are
   acting now `hot`, forces as <Arrow>, current/air/liquid/light as <Flow>, contacts/lamps/heat as <Glow>, at most 2
   <Callout>s visible at once, <Steps> with 2-4 stage labels. Text must be large (>= 24 px) and short. Numbers drawn
   on screen must be numbers the narrator says in this beat. Everything moves smoothly; nothing pops without cause.
   No external images, no randomness, no Date, no window/document, no effects. Valid TSX for React 19 + TypeScript 5
   strict (type every function parameter).
5. stills: 3-5 moments to check, each "after_word" (a spoken word in this beat) and what must be visible then.

Accuracy beats beauty. If the narration says something the drawing cannot show accurately, show less, correctly."""


def _kit_text() -> str:
    return KIT.read_text(encoding="utf-8")


def _example() -> str:
    return ("Worked example (a wall light switch; matches the standard expected):\n--- toggle.model.ts ---\n"
            + EX_MODEL.read_text(encoding="utf-8") + "\n--- toggle.tsx ---\n" + EX_COMP.read_text(encoding="utf-8"))


def est_words(narration: str, wps: float = 2.8, start: float = 0.15) -> list[dict]:
    words = narration.split()
    out, t = [], start
    for w in words:
        d = max(0.18, len(w) * 0.055)
        out.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += 1 / wps
    return out


# ---- checks -------------------------------------------------------------------------------------------------------
BANNED = re.compile(r"\b(eval|Function\s*\(|fetch|XMLHttpRequest|window|document|globalThis|process|require|localStorage|"
                    r"setTimeout|setInterval|Date|Math\.random|import\s*\()\b|dangerouslySetInnerHTML|<script|<foreignObject|<image\b")


def static_check(mid: str, model_ts: str, comp: str) -> list[str]:
    errs = []
    for line in re.findall(r"^\s*import[^\n]*", comp, flags=re.M):
        if not re.search(r'from\s+"(react|\.\./scenes/v3/mechkit|\./' + re.escape(mid) + r'\.model)"', line):
            errs.append(f"component: import not allowed: {line.strip()}")
    if re.search(r"^\s*import", model_ts, flags=re.M):
        errs.append("model: must have no imports")
    if "export function model(" not in model_ts:
        errs.append("model: must `export function model(t: number, cues: Record<string, number>)`")
    if "export default function Mech(" not in comp:
        errs.append("component: must `export default function Mech()`")
    for name, src in (("model", model_ts), ("component", comp)):
        m = BANNED.search(src)
        if m:
            errs.append(f"{name}: not allowed: {m.group(0)}")
    return errs


def write_index(ids: list[str]) -> None:
    lines = ["// Generated per Short by trend/mech.py. Committed empty; each run rewrites it.", 'import React from "react";']
    lines += [f'import M{k} from "./{i}";' for k, i in enumerate(ids)]
    lines += ["", "export const GEN: Record<string, React.FC> = {" + ", ".join(f'"{i}": M{k}' for k, i in enumerate(ids)) + "};", ""]
    (GEN / "index.ts").write_text("\n".join(lines), encoding="utf-8")


def _run(cmd: list[str], cwd: Path, timeout: int = 600) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr)


def compile_check(mid: str) -> list[str]:
    code, out = _run(["npx", "tsc", "--noEmit"], ANIM, 300)
    if code == 0:
        return []
    mine = [l for l in out.splitlines() if f"gen/{mid}" in l.replace("\\", "/")]
    return ["typescript: " + l.strip() for l in (mine or out.splitlines())[:12]]


def model_tests(mid: str, tests: list[dict]) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    js = OUT / f"{mid}.model.mjs"
    code, out = _run(["npx", "esbuild", f"src/gen/{mid}.model.ts", "--format=esm", f"--outfile={js}", "--log-level=error"], ANIM, 120)
    if code != 0:
        return ["model does not build: " + out.strip()[:400]]
    runner = OUT / f"{mid}.test.mjs"
    runner.write_text(
        f'import {{ model }} from "./{mid}.model.mjs";\n'
        f"const tests = {json.dumps(tests)};\nconst errs = [];\n"
        "for (const c of tests) {\n"
        "  const cues = Object.fromEntries(c.cues.map((x) => [x.word.toLowerCase(), x.s]));\n"
        "  let s; try { s = model(c.t, cues); } catch (e) { errs.push(`${c.name}: model threw ${e}`); continue; }\n"
        "  for (const k of c.checks) { const v = s[k.key];\n"
        "    if (typeof v !== 'number' || Number.isNaN(v)) errs.push(`${c.name}: ${k.key} missing`);\n"
        "    else if (v < k.min - 1e-6 || v > k.max + 1e-6) errs.push(`${c.name}: ${k.key} = ${v.toFixed(3)} not in [${k.min}, ${k.max}]`); }\n"
        "}\n"
        "for (let t = 0; t <= 12; t += 0.05) { const s = model(t, {}); for (const [k, v] of Object.entries(s))"
        " if (!Number.isFinite(v)) { errs.push(`t=${t.toFixed(2)}: ${k} not finite`); break; } }\n"
        "console.log(JSON.stringify(errs));\n", encoding="utf-8")
    code, out = _run(["node", str(runner)], ANIM, 60)
    try:
        return json.loads(out.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return ["model tests did not run: " + out.strip()[:300]]


def preview(mid: str, narration: str, stills: list[dict]) -> tuple[list[str], list[tuple[str, bytes]]]:
    """Render the cutaway alone at half size with estimated word timings; return errors and the stills."""
    words = est_words(narration)
    secs = round(words[-1]["e"] + 0.9, 2) if words else 5
    OUT.mkdir(parents=True, exist_ok=True)
    props = OUT / f"{mid}.props.json"
    props.write_text(json.dumps({"id": mid, "seconds": secs, "words": words}))
    mp4 = OUT / f"{mid}.mp4"
    code, out = _run(["npx", "remotion", "render", "src/index.ts", "MechPreview", str(mp4), f"--props={props}", "--scale=0.5",
                      "--concurrency=4", "--log=error"], ANIM, 600)
    if code != 0 or not mp4.exists():
        return ["the animation failed to render: " + "\n".join(out.strip().splitlines()[-8:])[:800]], []
    norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())  # noqa: E731
    shots = []
    for k, st in enumerate(stills[:5]):
        w = next((x for x in words if norm(x["w"]) == norm(st["after_word"])), None)
        t = min(secs - 0.1, (w["e"] + 0.45) if w else secs * (k + 1) / (len(stills) + 1))
        png = OUT / f"{mid}-{k}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1",
                        "-vf", "crop=iw:ih*0.56:0:ih*0.12", "-q:v", "3", str(png)], check=False)
        if png.exists():
            shots.append((f"after '{st['after_word']}' (t = {t:.1f} s): must show: {st['expect']}", png.read_bytes()))
    return ([] if shots else ["no stills could be taken from the preview"]), shots


def verify(beat: dict, spec: dict, architecture: str, shots: list[tuple[str, bytes]], photo: dict | None) -> dict:
    """Independent blind verifier: sees the stills, the narration, the architecture and the real photo; never the code."""
    content: list = [{"type": "text", "text": (
        f"Narration of this beat: {beat['narration']}\nWhat the animation must explain: {spec.get('subject')}\n"
        f"Parts: {', '.join(spec.get('parts') or [])}\nSequence: "
        + "; ".join(f"on '{s['word']}': {s['happens']}" for s in spec.get("sequence") or [])
        + f"\n\nThe builder's architecture notes (with sources):\n{architecture[:3000]}")}]
    if photo:
        content += [{"type": "text", "text": f"A real photo of the thing ({photo.get('caption', '')}):"},
                    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.standard_b64encode(photo["data"]).decode()}}]
    for cap, data in shots:
        content += [{"type": "text", "text": "Still " + cap},
                    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.standard_b64encode(data).decode()}}]
    content.append({"type": "text", "text": (
        "You are an independent physics and engineering reviewer; you did not build this. Check, still by still: "
        "(1) are the parts the real ones, in the real arrangement and rough proportions (compare with the photo and the "
        "architecture)? (2) is the state at each moment correct for what the narrator has just said (right direction, "
        "order, coupling; nothing happening too early or too late)? (3) is anything invented, wrong or misleading "
        "(a part that does not exist, a wrong force direction, a number not in the narration)? (4) could a viewer with the "
        "sound off see WHAT moves and HOW it works? (5) is it legible (labels readable, not cluttered, nothing off-plate)? "
        "blockers = only real errors that must be fixed (accuracy, wrong state, illegible); style wishes go in notes. "
        "ok = no blockers.")})
    try:
        return llm.ask("You verify technical animations for physical accuracy before publication.", content, VERDICT,
                       effort="high", max_tokens=6000, label="mechanism review")
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "blockers": [f"review unavailable: {type(e).__name__}"], "notes": ""}


# ---- the loop -----------------------------------------------------------------------------------------------------
def build(mid: str, plan: dict, beat: dict, photo: dict | None, log: list[str], others: list[str]) -> bool:
    """Write, test, preview and verify one cutaway. True when it passed; files stay in src/gen/."""
    spec = beat["visual"].get("mechanism") or {}
    claims = {c["id"]: c for c in plan.get("claims", [])}
    srcs = {s["id"]: s for s in plan.get("sources", [])}
    facts = []
    for cid in beat.get("claims", []):
        c = claims.get(cid) or {}
        facts.append(f"- {c.get('narration', '')} [support: {c.get('support', '')}; limits: {c.get('limitations', '')}] (sources: " + "; ".join(f"{srcs[s].get('title', '')} {srcs[s].get('url', '')}" for s in c.get("sources", []) if s in srcs) + ")")
    brief = (f"ID: {mid}\nShort's title: {plan.get('title')}\nThis beat's narration (the animation plays while it is said): "
             f"{beat['narration']}\nWhat to show: {spec.get('subject')}\nParts: {', '.join(spec.get('parts') or [])}\n"
             "Sequence (cue word -> what happens): " + "; ".join(f"'{s['word']}' -> {s['happens']}" for s in spec.get("sequence") or [])
             + "\nChecked facts for this beat:\n" + "\n".join(facts))
    feedback = ""
    prev = None
    for rnd in range(3):  # first build + up to 2 fix rounds
        content: list = [{"type": "text", "text": RULES}, {"type": "text", "text": "The mechanism kit (the only drawing parts):\n" + _kit_text()},
                         {"type": "text", "text": _example()}, {"type": "text", "text": brief}]
        if photo:
            content += [{"type": "text", "text": f"The real thing (match its shape and layout): {photo.get('caption', '')}"},
                        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.standard_b64encode(photo["data"]).decode()}}]
        if prev:
            content.append({"type": "text", "text": "Your previous version:\n--- model ---\n" + prev["model_ts"] + "\n--- component ---\n"
                            + prev["component_tsx"] + "\n\nFix exactly these problems (keep everything that was right):\n" + feedback})
        try:
            g = llm.ask("You are a precise technical animator and mechanical engineer.", content, GEN_SCHEMA,
                        search=0, fetch=0, effort="medium" if prev else "high",
                        max_tokens=64000, label=f"mechanism {mid} round {rnd + 1}")
        except llm.BudgetExceeded as e:
            log.append(f"mechanism {mid}: stopped, {e}")
            break
        except Exception as e:  # noqa: BLE001
            log.append(f"mechanism {mid}: generator failed ({type(e).__name__})")
            return False
        prev = g
        arch = re.sub(r"^\s*(//\s*)?", "", g["architecture"], flags=re.M)
        model_ts = "// VERIFIED_ARCHITECTURE\n" + "\n".join("// " + l for l in arch.splitlines() if l.strip()) + "\n" + \
            re.sub(r"^(\s*//[^\n]*\n)+", "", g["model_ts"])
        GEN.mkdir(parents=True, exist_ok=True)
        (GEN / f"{mid}.model.ts").write_text(model_ts, encoding="utf-8")
        (GEN / f"{mid}.tsx").write_text(g["component_tsx"], encoding="utf-8")
        errs = static_check(mid, g["model_ts"], g["component_tsx"])
        if not errs:
            write_index(others + [mid])
            errs = compile_check(mid)
        if not errs:
            errs = model_tests(mid, g["tests"])
        shots: list = []
        if not errs:
            errs, shots = preview(mid, beat["narration"], g["stills"])
        if not errs:
            v = verify(beat, spec, g["architecture"], shots, photo)
            errs = v.get("blockers") or ([] if v.get("ok") else ["the reviewer did not pass it"])
            if not errs:
                log.append(f"mechanism {mid}: passed (round {rnd + 1}){'; notes: ' + v.get('notes', '')[:200] if v.get('notes') else ''}")
                (OUT / f"{mid}.architecture.txt").write_text(g["architecture"], encoding="utf-8")
                return True
        feedback = "\n".join(f"- {e}" for e in errs[:12])
        log.append(f"mechanism {mid} round {rnd + 1}: " + "; ".join(errs)[:1500])
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "log.txt").write_text("\n".join(log), encoding="utf-8")
    for f in (GEN / f"{mid}.model.ts", GEN / f"{mid}.tsx"):
        f.unlink(missing_ok=True)
    write_index(others)
    return False


def build_all(plan: dict, by_id: dict, ep_id: str, log: list[str]) -> tuple[dict, list[str]]:
    """Every MECHANISM beat gets its cutaway. A beat whose cutaway fails becomes its real photo (or is cut)."""
    ids: list[str] = []
    for i, b in enumerate(plan["beats"]):
        v = b["visual"]
        if v.get("type") != "MECHANISM":
            continue
        mid = f"m_{ep_id.replace('-', '_').lower()}_b{i + 1}"
        if build(mid, plan, b, by_id.get(v.get("photo_id")), log, ids):
            ids.append(mid)
            v["mech_id"] = mid
        elif v.get("photo_id") in by_id:
            v["type"] = "REAL_PHOTO"
            log.append(f"beat {i + 1}: cutaway did not pass; showing the real photo instead")
        else:
            v["type"] = "DROP"
    keep = [k for k, b in enumerate(plan["beats"]) if b["visual"].get("type") != "DROP"]
    if len(keep) != len(plan["beats"]):
        plan = {**plan, "beats": [plan["beats"][k] for k in keep]}
        log.append("cut beat(s) whose cutaway did not pass and had no photo")
    write_index(ids)
    return plan, ids


def save_to(folder: Path, ids: list[str]) -> None:
    d = folder / "short-1" / "mech"
    d.mkdir(parents=True, exist_ok=True)
    for mid in ids:
        for suf in (".tsx", ".model.ts"):
            shutil.copy(GEN / f"{mid}{suf}", d / f"{mid}{suf}")


def restore_from(folder: Path) -> list[str]:
    d = folder / "short-1" / "mech"
    ids = []
    if d.is_dir():
        GEN.mkdir(parents=True, exist_ok=True)
        for f in sorted(d.glob("*.tsx")):
            if f.name.endswith(".model.ts"):
                continue
            mid = f.stem
            shutil.copy(f, GEN / f.name)
            shutil.copy(d / f"{mid}.model.ts", GEN / f"{mid}.model.ts")
            ids.append(mid)
    write_index(ids)
    return ids
