"""Render titles' partner art: one thumbnail / Shorts cover per video from the private config/packaging.yml, check the
packaging rules, store the images privately in R2 and write a private review record with a signed link.

    python scripts/render_packaging.py <run_id> [job ...]

config/packaging.yml (private):
    videos:
      <job id>:
        video_id: ...            # YouTube id, when uploaded
        format: short | long     # short = 1080x1920 cover, long = 1280x720 thumbnail
        title: ...               # the title to use on YouTube
        claims: [...]            # ledger claims the title/thumbnail text rests on
        thumb: {ThumbSpec}       # see animation/src/kit/ThumbV2.tsx
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "packaging"
LIMITS = {"short": 60, "long": 70}  # YouTube allows 100; ours must read in full on a phone


def words(spec: dict) -> list[str]:
    ws = []
    for line in spec.get("lines", []):
        t = line if isinstance(line, str) else line.get("t", "")
        ws += t.replace("*", "").split()
    return ws


def check(job: str, v: dict) -> list[str]:
    """Packaging rules from docs/growth/PLAYBOOK.md. Returns a list of problems (empty = pass)."""
    p = []
    t = v.get("title", "")
    if not t:
        p.append("no title")
    if len(t) > LIMITS[v["format"]]:
        p.append(f"title {len(t)} chars > {LIMITS[v['format']]}")
    if t.isupper():
        p.append("title in all caps")
    if len(re.findall(r"[!?]", t)) > 2:
        p.append("title has more than 2 ?/!")
    if not v.get("claims"):
        p.append("no ledger claims listed for the title/thumbnail text")
    n = len(words(v.get("thumb", {})))
    if not 1 <= n <= 6:
        p.append(f"thumbnail text has {n} words (want 1-6)")
    return p


def render(job: str, v: dict) -> Path:
    comp = "ThumbShort" if v["format"] == "short" else "ThumbLong"
    props = OUT / f"{job}.props.json"
    props.write_text(json.dumps({"spec": v["thumb"]}))
    out = OUT / f"{job}.jpg"
    subprocess.run(["npx", "remotion", "still", "src/index.ts", comp, str(out), f"--props={props}", "--image-format=jpeg",
                    "--jpeg-quality=92", "--log=error"], cwd=ROOT / "animation", check=True)
    return out


def sheet(images: list[Path], dest: Path) -> None:
    """Review sheet: every image scaled to the same height, side by side (phone-shelf size)."""
    if not images:
        return
    args, filt = [], []
    for i, im in enumerate(images):
        args += ["-i", str(im)]
        filt.append(f"[{i}:v]scale=-2:420,pad=iw+16:436:8:8:color=black[v{i}]")
    filt.append("".join(f"[v{i}]" for i in range(len(images))) + f"hstack=inputs={len(images)}[out]" if len(images) > 1 else "[v0]copy[out]")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args, "-filter_complex", ";".join(filt), "-map", "[out]",
                    "-q:v", "3", str(dest)], check=True)


def main() -> None:
    run_id = sys.argv[1]
    only = set(sys.argv[2:])
    cfg = yaml.safe_load((ROOT / "config" / "packaging.yml").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    rows, imgs, failed = [], {"short": [], "long": []}, False
    for job, v in cfg["videos"].items():
        if only and job not in only:
            continue
        problems = check(job, v)
        img = render(job, v)
        kb = img.stat().st_size // 1024
        if kb > 2000:
            problems.append(f"image {kb} KB > 2 MB")
        failed |= bool(problems)
        imgs[v["format"]].append(img)
        rows.append((job, v.get("video_id", ""), v["title"], len(v["title"]), " ".join(words(v["thumb"])), kb, problems))
        print(f"{'PASS' if not problems else 'FAIL'} {job}: {len(v['title'])} chars, {kb} KB" + (f" ({'; '.join(problems)})" if problems else ""))
    for fmt, ims in imgs.items():
        sheet(ims, OUT / f"sheet_{fmt}.jpg")
    link = ""
    try:
        sys.path.insert(0, str(ROOT))
        from studio.storage import Gateway

        gw = Gateway()
        prefix = f"previews/packaging/{run_id}"
        for f in sorted(OUT.glob("*.jpg")):
            gw.put(f, f"{prefix}/{f.name}")
        link = gw.sign(prefix)
    except Exception as e:  # noqa: BLE001
        print(f"::warning::private upload failed: {type(e).__name__}")
    md = [f"## Packaging (titles + thumbnails), run {run_id}", "",
          f"**Private review link (expires in 7 days):** {link}" if link else "*(no review link: upload failed)*", "",
          "| Job | Video | Title | Chars | Thumbnail text | KB | Checks |", "|---|---|---|---|---|---|---|"]
    for job, vid, title, n, tw, kb, pr in rows:
        md.append(f"| {job} | {vid} | {title} | {n} | {tw} | {kb} | {'PASS' if not pr else 'FAIL: ' + '; '.join(pr)} |")
    (OUT / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("summary written (private); link not printed to public logs")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
