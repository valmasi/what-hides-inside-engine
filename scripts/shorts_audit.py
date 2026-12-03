"""Shorts audit: scores a rendered Short against the retention playbook (docs/growth/PLAYBOOK.md). Free tools only:
the render's own timeline.json plus FFmpeg scene detection on the finished video. Writes build/<comp>/audit.json.

    python scripts/shorts_audit.py build/<composition>

Metrics (targets come from the playbook and are revised by the daily growth task as evidence comes in):
  first_word_s          narration starts within 0.5 s (no intro, no logo)
  hook_s                the first sentence (the hook) lands within ~3 s
  hook_is_question_or_surprise   first sentence ends with ? or !
  first_visual_change_s a visible change inside the first 1.0 s
  max_static_s          the longest stretch with no visible change (target <= 2.5 s)
  changes_per_10s       visual changes per 10 seconds (target >= 4)
  words_per_s           pace (target 2.6-3.6 for an energetic explainer)
  duration_s            target 25-45 s
  loop_overlap          shared content words between the last and first sentence (a loopable ending scores > 0.15)
"""
from __future__ import annotations

import json
import re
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


def content_words(s: str) -> set[str]:
    return {w for w in re.sub(r"[^a-z0-9 ]", " ", s.lower()).split() if w not in STOP and len(w) > 2}


def audit(build: Path) -> dict:
    tl = json.loads((build / "timeline.json").read_text())
    words = [w for sc in tl["scenes"] for w in sc["words"]]
    dur = float(tl["seconds"])
    text = " ".join(w["w"] for w in words)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s]
    first_end = 0.0
    n_first = len(sents[0].split()) if sents else 0
    if words and n_first:
        first_end = words[min(n_first, len(words)) - 1]["e"]
    videos = [p for p in build.glob("*.mp4") if p.name != "picture.mp4"]
    cuts = scene_changes(videos[0]) if videos else []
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
