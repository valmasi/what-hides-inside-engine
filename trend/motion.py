"""AI motion for real photos (owner 2026-12-17: "Hook + 2 key photos", Runway gen4_turbo, about $0.05 per second).

Rules:
- Only the hook photo and 2 key photos per Short, and only photos the picture check marked "animatable": a modern photo
  with no people (faces warp in AI video) that is not archival (AI motion would invent movement in a real past scene).
- The prompt asks for subtle, natural motion only and to preserve the photograph exactly.
- Every clip is checked against its original photo by Claude (frames at the start, middle and end). Warping, new
  objects, text or anything misleading -> the clip is dropped and the beat keeps the still photo with a camera move.
- A monthly budget (config trend.motion_month_cap_usd) stops generation when reached. Clips live on the runner only.
Key: RUNWAYML_API_SECRET (engine repo, environment `publish`). Without it this step does nothing.
"""
from __future__ import annotations

import base64
import json
import math
import os
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import llm

API = "https://api.dev.runwayml.com/v1/"
HEAD = {"X-Runway-Version": "2024-11-06", "Content-Type": "application/json"}
USD_PER_SECOND = 0.05  # gen4_turbo: 5 credits per second at $0.01 per credit
RATIOS = [(1584 / 672, "1584:672"), (1280 / 720, "1280:720"), (1104 / 832, "1104:832"), (1.0, "960:960"),
          (832 / 1104, "832:1104"), (720 / 1280, "720:1280")]
MOTION_WORDS = {"push": "a very slow camera push-in", "pull": "a very slow camera pull-back",
                "pan-left": "a very slow camera pan to the left", "pan-right": "a very slow camera pan to the right",
                "tilt-up": "a very slow camera tilt upwards", "tilt-down": "a very slow camera tilt downwards"}


def _req(method: str, path: str, body: dict | None = None) -> dict:
    h = {**HEAD, "Authorization": "Bearer " + os.environ["RUNWAYML_API_SECRET"]}
    req = urllib.request.Request(API + path, method=method, headers=h,
                                 data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")


def _ratio(w: int, h: int) -> str | None:
    a = w / h
    if not 0.5 <= a <= 2.35:
        return None
    return min(RATIOS, key=lambda x: abs(math.log(x[0] / a)))[1]


def generate(jpeg: bytes, w: int, h: int, motion: str, seconds: int, dest: Path) -> int:
    """One clip -> dest (mp4). Returns seconds billed (0 if nothing was generated)."""
    ratio = _ratio(w, h)
    if not ratio or len(jpeg) > 3_000_000:
        return 0
    prompt = (f"{MOTION_WORDS.get(motion, MOTION_WORDS['push'])}, steady and smooth. Only subtle, natural movement where it "
              "already belongs in the scene (water, clouds, smoke, light, leaves). Preserve the photograph exactly: the same "
              "objects, shapes, materials, colours and composition. No new objects, no people, no text, no morphing.")
    body = {"model": "gen4_turbo", "promptImage": "data:image/jpeg;base64," + base64.b64encode(jpeg).decode(),
            "promptText": prompt, "ratio": ratio, "duration": seconds, "seed": 7}
    for attempt in range(2):
        task = _req("POST", "image_to_video", body)
        for _ in range(60):  # up to ~6 minutes
            time.sleep(6)
            t = _req("GET", f"tasks/{task['id']}")
            if t.get("status") == "SUCCEEDED":
                with urllib.request.urlopen(t["output"][0], timeout=120) as r:
                    dest.write_bytes(r.read())
                return seconds
            if t.get("status") in ("FAILED", "CANCELLED"):
                code = t.get("failureCode") or ""
                print(f"  motion clip failed ({code or 'unknown'})")
                if code.startswith(("SAFETY", "ASSET", "INPUT_PREPROCESSING.SAFETY")) or attempt == 1:
                    return 0
                break  # retryable: try once more
        else:
            return 0
    return 0


CHECK_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["ok", "problem"],
                "properties": {"ok": {"type": "boolean"}, "problem": {"type": "string"}}}


def check(photo: bytes, clip: Path, seconds: int) -> bool:
    """Compare frames of the clip with the original photo: faithful, subtle, nothing invented."""
    frames = []
    for t in (0.3, seconds / 2, max(0.5, seconds - 0.3)):
        out = clip.with_suffix(f".{t:.1f}.jpg")
        try:
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(clip),
                            "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", str(out)], check=False, timeout=60)
        except (OSError, subprocess.SubprocessError) as e:  # no ffmpeg / bad clip: the clip is simply not used
            print(f"  motion check could not read the clip ({type(e).__name__})")
            return False
        if out.exists():
            frames.append(out.read_bytes())
    if len(frames) < 3:
        return False
    img = lambda b: {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",  # noqa: E731
                                                  "data": base64.standard_b64encode(b).decode()}}
    content = [{"type": "text", "text": "Original photo:"}, img(photo),
               {"type": "text", "text": "Frames from the AI-animated clip (start, middle, end):"}, *[img(f) for f in frames],
               {"type": "text", "text": "ok = the clip is the same photo with only subtle natural motion: no warped or melting "
                "shapes, no new or vanishing objects, no people, faces or text appearing, nothing that changes what the photo "
                "shows. Otherwise ok = false with the problem."}]
    try:
        r = llm.ask("You check AI-animated documentary photos for faithfulness.", content, CHECK_SCHEMA, effort="low",
                    max_tokens=1500, label="motion check", model=llm.SMALL)
    except Exception as e:  # noqa: BLE001
        print(f"  motion check unavailable ({type(e).__name__})")
        return False
    if not r.get("ok"):
        print(f"  motion clip rejected: {r.get('problem', '')[:120]}")
    return bool(r.get("ok"))


def animate(plan: dict, lib: list[dict], visuals: list[dict], out: Path, month_spent: float, month_cap: float) -> float:
    """Animate the hook photo + 2 key photos (if animatable). Mutates visuals (adds clip/clip_seconds). Returns USD."""
    if not os.environ.get("RUNWAYML_API_SECRET"):
        return 0.0
    by_id = {p["id"]: p for p in lib}
    # beats that cut or zoom on a named word keep the still photo (the camera move IS the timing)
    photo_beats = [i for i, v in enumerate(visuals) if v.get("kind") == "photo" and not v.get("focus") and not v.get("then")]
    animatable = [i for i in photo_beats if by_id.get(plan["beats"][i]["visual"].get("photo_id"), {}).get("animatable")]
    chosen: list[int] = []
    if 0 in animatable:
        chosen.append(0)
    used = {plan["beats"][i]["visual"]["photo_id"] for i in chosen}
    rest = [i for i in animatable if i != 0]
    # spread the two key photos across the Short (middle and late), distinct photos
    for i in sorted(rest, key=lambda k: abs(k - len(visuals) * 0.6)):
        pid = plan["beats"][i]["visual"]["photo_id"]
        if pid not in used and len(chosen) < 3:
            chosen.append(i)
            used.add(pid)
    spent = 0.0
    for i in sorted(chosen):
        b = plan["beats"][i]
        words = len(b["narration"].split())
        seconds = int(min(10, max(5, math.ceil(words / 2.3 + 1.2))))
        if month_spent + spent + seconds * USD_PER_SECOND > month_cap:
            print("  motion: monthly cap reached")
            break
        p = by_id[b["visual"]["photo_id"]]
        from PIL import Image
        import io
        w, h = Image.open(io.BytesIO(p["data"])).size
        dest = out / f"b{i + 1}.mp4"
        try:
            billed = generate(p["data"], w, h, b["visual"].get("motion", "push"), seconds, dest)
        except (urllib.error.URLError, KeyError, ValueError) as e:
            print(f"  motion clip error ({type(e).__name__})")
            billed = 0
        spent += billed * USD_PER_SECOND
        try:
            good = bool(billed) and check(p["data"], dest, billed)
        except Exception as e:  # noqa: BLE001 - a clip problem must never stop the Short
            print(f"  motion check failed ({type(e).__name__})")
            good = False
        if good:
            visuals[i]["clip"] = f"trend/{dest.name}"
            visuals[i]["clip_seconds"] = billed
            visuals[i]["credit"] = visuals[i]["credit"] + " (animated with AI: Runway)"
    print(f"  motion: {sum(1 for v in visuals if v.get('clip'))} clip(s) used, ≈ ${spent:.2f}")
    return spent
