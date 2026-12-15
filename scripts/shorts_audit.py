"""Shorts audit: scores a rendered Short against the retention playbook (docs/growth/PLAYBOOK.md). Free tools only:
the render's own timeline.json plus a regional pixel diff of the finished video (FFmpeg decodes small grey frames;
numpy compares them block by block, so a single pop-in, stamp or punch-in counts as a visible change even when the
whole-frame scene score stays low). The caption band is masked out: word highlights are not scene changes.
Writes build/<comp>/audit.json.

    python scripts/shorts_audit.py build/<composition>

Metrics (targets come from the playbook and are revised by the daily growth task as evidence comes in):
  first_word_s          narration starts within 0.5 s (no intro, no logo)
  hook_s                the first sentence (the hook) lands within ~3 s
  hook_is_question_or_surprise   first sentence ends with ? or !
  first_visual_change_s a visible change inside the first 1.0 s (regional pixel diff, captions masked)
  max_static_s          the longest stretch with no visible change (target <= 2.5 s)
  changes_per_10s       visual changes per 10 seconds (target >= 4)
  words_per_s           pace (target 2.6-3.6 for an energetic explainer)
  duration_s            target 25-45 s
  loop_overlap          shared content words between the last and first sentence (a loopable ending scores > 0.15)
"""
from __future__ import annotations

import json
import re

import numpy as np
import subprocess
import sys
from pathlib import Path

STOP = set("a an the and or but so to of in on at for with is are was were be it its it's that this those these you your we our "
           "they their there here what how why when does do did just not no yes can will would".split())


def scene_changes(video: Path, thresh: float = 0.08) -> list[float]:
    """Times (s) where consecutive frames differ by more than `thresh` (FFmpeg scene score), sampled at 10 fps."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf",
           f"fps=10,scale=270:-1,select='gt(scene,{thresh})',showinfo", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stderr
    return [float(m) for m in re.findall(r"pts_time:([0-9.]+)", out)]


# Small grey frames: 90x160 at 10 fps. Blocks of 10x10 px (= 120x120 px of the 1080x1920 original).
DW, DH, FPS, BLOCK = 90, 160, 10, 10
CAPTION_ROWS = (108, 130)  # captions sit at y 1330-1500 of 1920 (= rows ~111-125): masked out
BLOCK_THRESH = 20.0        # mean absolute grey-level change in one block between consecutive samples
DEBOUNCE_S = 0.4           # one change at most every 0.4 s (continuous motion is not a new change every frame)


def decode_grey(video: Path) -> np.ndarray:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video), "-vf",
           f"fps={FPS},scale={DW}:{DH},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (DW * DH)
    return np.frombuffer(raw[: n * DW * DH], dtype=np.uint8).reshape(n, DH, DW)


def block_diffs(frames: np.ndarray) -> np.ndarray:
    """Per consecutive frame pair: the largest mean absolute change of any block outside the caption band."""
    if len(frames) < 2:
        return np.zeros(0)
    f = frames.astype(np.float32)
    keep = np.ones(DH, dtype=bool)
    keep[CAPTION_ROWS[0]:CAPTION_ROWS[1]] = False
    d = np.abs(f[1:] - f[:-1])
    d[:, ~keep, :] = 0
    nb_h, nb_w = DH // BLOCK, DW // BLOCK
    d = d[:, : nb_h * BLOCK, : nb_w * BLOCK].reshape(len(d), nb_h, BLOCK, nb_w, BLOCK).mean(axis=(2, 4))
    return d.reshape(len(d), -1).max(axis=1)


def change_times(diffs: np.ndarray, thresh: float = BLOCK_THRESH, debounce: float = DEBOUNCE_S) -> list[float]:
    """Times (s) of visible changes: a block changed by more than `thresh`, at most one per `debounce` seconds."""
    out: list[float] = []
    for i, v in enumerate(diffs):
        t = (i + 1) / FPS
        if v > thresh and (not out or t - out[-1] >= debounce - 1e-9):
            out.append(round(t, 2))
    return out


def content_words(s: str) -> set[str]:
    return {w for w in re.sub(r"[^a-z0-9 ]", " ", s.lower()).split() if w not in STOP and len(w) > 2}


def audit(build: Path) -> dict:
    tl = json.loads((build / "timeline.json").read_text())
    # word times are local to each scene: shift them to episode time (multi-scene Shorts, e.g. the dossier format)
    words = [{**w, "s": w["s"] + sc["from"] / tl["fps"], "e": w["e"] + sc["from"] / tl["fps"]} for sc in tl["scenes"] for w in sc["words"]]
    dur = float(tl["seconds"])
    text = " ".join(w["w"] for w in words)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s]
    first_end = 0.0
    n_first = len(sents[0].split()) if sents else 0
    if words and n_first:
        first_end = words[min(n_first, len(words)) - 1]["e"]
    videos = [p for p in build.glob("*.mp4") if p.name != "picture.mp4"]
    scene_cuts = scene_changes(videos[0]) if videos else []
    diffs = block_diffs(decode_grey(videos[0])) if videos else np.zeros(0)
    cuts = change_times(diffs) if len(diffs) else scene_cuts
    pts = [0.0] + sorted(set(round(c, 1) for c in cuts)) + [dur]
    max_static = max((b - a for a, b in zip(pts, pts[1:])), default=dur)
    m = {
        "duration_s": round(dur, 2),
        "first_word_s": round(words[0]["s"], 2) if words else None,
        "hook_text": sents[0] if sents else "",
        "hook_s": round(first_end, 2),
        "hook_is_question_or_surprise": bool(sents and sents[0].rstrip().endswith(("?", "!"))),
        "first_visual_change_s": round(cuts[0], 2) if cuts else None,
        "max_static_s": round(max_static, 2),
        "changes_per_10s": round(len(cuts) / max(dur, 1) * 10, 2),
        "words_per_s": round(len(words) / max(1e-6, (words[-1]["e"] - words[0]["s"])), 2) if words else None,
        "scene_cuts_per_10s": round(len(scene_cuts) / max(dur, 1) * 10, 2),
        "block_diff_p50_p90_max": [round(float(x), 1) for x in np.percentile(diffs, [50, 90, 100])] if len(diffs) else None,
        "loop_overlap": round(len(content_words(sents[-1]) & content_words(sents[0])) / max(1, len(content_words(sents[0]))), 2) if len(sents) > 1 else 0.0,
    }
    checks = {
        "starts_immediately": m["first_word_s"] is not None and m["first_word_s"] <= 0.5,
        "fast_hook": 0 < m["hook_s"] <= 3.2,
        "hook_punctuation": m["hook_is_question_or_surprise"],
        "instant_motion": m["first_visual_change_s"] is not None and m["first_visual_change_s"] <= 1.0,
        "no_long_static": m["max_static_s"] <= 2.5,
        "dense_changes": m["changes_per_10s"] >= 4,
        "energetic_pace": m["words_per_s"] is not None and 2.6 <= m["words_per_s"] <= 3.6,
        "short_length": 25 <= dur <= 45,
        "loopable_ending": m["loop_overlap"] >= 0.15,
    }
    score = round(100 * sum(checks.values()) / len(checks))
    return {"metrics": m, "checks": checks, "score": score, "cuts_s": [round(c, 2) for c in cuts][:400]}


if __name__ == "__main__":
    b = Path(sys.argv[1])
    r = audit(b)
    (b / "audit.json").write_text(json.dumps(r, indent=1))
    print(f"shorts_audit score={r['score']} " + " ".join(f"{k}={'Y' if v else 'n'}" for k, v in r["checks"].items()))
