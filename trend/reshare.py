"""Re-share route: official public-domain / open-licence footage (NASA, Wikimedia Commons PD/CC0/CC BY) made into a
vertical Short on the cloud runner: up to 58 s, blurred fill behind the original frame, a credit line on screen, the
original sound. The file lives only on the runner and is deleted with it."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .scan import _get

ROOT = Path(__file__).resolve().parents[1]


def _nasa_file(nasa_id: str) -> str:
    files = json.loads(_get(f"https://images-assets.nasa.gov/video/{nasa_id}/collection.json"))
    mp4 = [f for f in files if f.lower().endswith(".mp4")]
    for pref in ("~medium.mp4", "~mobile.mp4", "~large.mp4", "~orig.mp4"):
        for f in mp4:
            if f.endswith(pref):
                return f.replace("http://", "https://")
    if not mp4:
        raise RuntimeError("no mp4 in the NASA collection")
    return mp4[0].replace("http://", "https://")


def _download(url: str, dest: Path, limit_mb: int = 400) -> None:
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "what-hides-inside-engine/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        got = 0
        while chunk := r.read(1 << 20):
            got += len(chunk)
            if got > limit_mb << 20:
                raise RuntimeError("source file too large")
            f.write(chunk)


def make(src: dict, out_dir: Path, title: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = out_dir / "source_video"
    url = _nasa_file(src["id"]) if src["source"] == "nasa" else src["url"]
    _download(url, raw)
    credit = "Video: NASA (public domain)" if src["source"] == "nasa" else f"Video: {src.get('artist') or 'Wikimedia Commons'}, {src['licence']}"
    credit = credit.replace(":", "\\:").replace("'", "’")
    head = title.replace(":", "\\:").replace("'", "’")[:60]
    vf = ("[0:v]split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];"
          "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
          f"drawtext=text='{head}':fontcolor=white:fontsize=54:x=(w-text_w)/2:y=300:box=1:boxcolor=black@0.55:boxborderw=18,"
          f"drawtext=text='{credit}':fontcolor=white@0.9:fontsize=34:x=(w-text_w)/2:y=h-360:box=1:boxcolor=black@0.5:boxborderw=12,"
          "fps=30,format=yuv420p[v]")
    out = out_dir / "reshare.mp4"
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                     "-of", "csv=p=0", str(raw)], capture_output=True, text=True).stdout.strip())
    audio = ["-map", "0:a:0", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5"] if has_audio else ["-an"]
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw), "-t", "58", "-filter_complex", vf,
                    "-map", "[v]", *audio, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-movflags", "+faststart", str(out)], check=True)
    raw.unlink(missing_ok=True)
    return out
