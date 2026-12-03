"""Write a human-readable storyboard/shot list (and YouTube chapters) from episode.yml + timeline.json.
usage: python scripts/storyboard.py episodes/B-contactless/long [build/B-contactless/timeline.json]"""
import json
import sys
from pathlib import Path

import yaml

ep_dir = Path(sys.argv[1])
ep = yaml.safe_load((ep_dir / "episode.yml").read_text(encoding="utf-8"))
tl_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("build") / ep["composition"] / "timeline.json"
tl = json.loads(tl_path.read_text()) if tl_path.exists() else None
by_id = {s["id"]: s for s in tl["scenes"]} if tl else {}
fps = tl["fps"] if tl else 30


def tc(fr):
    s = fr / fps
    return f"{int(s // 60):d}:{s % 60:04.1f}"


lines = [f"# Storyboard · {ep['title_working']}", "", f"Episode `{ep['id']}` · {ep['kind']} · {ep.get('width', 1920)}x{ep.get('height', 1080)} @ {ep.get('fps', 30)} fps",
         f"Length: {tl['seconds']:.1f} s" if tl else "Length: (narrate first for timecodes)", "",
         "| # | Scene | Timecode | Dur (s) | Component / renderer | Purpose · camera | Claims | Illustr. |", "|---|---|---|---|---|---|---|---|"]
chapters = []
for i, s in enumerate(ep["scenes"], 1):
    t = by_id.get(s["id"])
    tcode = f"{tc(t['from'])}" if t else "–"
    dur = f"{t['seconds']:.1f}" if t else "–"
    lines.append(f"| {i} | `{s['id']}` | {tcode} | {dur} | {s['component']} / {s.get('renderer', 'remotion')} | {s.get('purpose', '')} {('· ' + s['camera']) if s.get('camera') else ''} | {', '.join(s.get('claims', []))} | {'yes' if s.get('illustrative') else ''} |")
    if s["component"] == "ChapterCard" and t:
        chapters.append((t["from"], s["props"]["title"]))
lines += ["", "## Narration by scene", ""]
for s in ep["scenes"]:
    if s.get("narration"):
        lines.append(f"**{s['id']}** — {s['narration']}\n")
if tl:
    ch = [(0, "The tap that isn't a payment")] + chapters
    text = "\n".join(f"{int(f / fps // 60)}:{int(f / fps % 60):02d} {name}" for f, name in ch)
    lines += ["## YouTube chapters", "", "```", text, "```"]
    (tl_path.parent / "chapters.txt").write_text(text, encoding="utf-8")
out = ep_dir / "storyboard.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote", out)
