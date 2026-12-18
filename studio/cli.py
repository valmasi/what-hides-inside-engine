"""Studio command line. Every production step runs in GitHub Actions; see .github/workflows/.

python -m studio.cli validate                    # schemas, ledgers, episodes
python -m studio.cli narrate  episodes/B-contactless/long
python -m studio.cli sound    episodes/B-contactless/long
python -m studio.cli assemble episodes/B-contactless/long   # mux Remotion video + mix + captions
python -m studio.cli qa       episodes/B-contactless/long
python -m studio.cli publish-preview episodes/B-contactless/long
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml

from . import audio, captions, qa
from .policy import load_policy, require_not_paused
from .spec import Episode, EvidenceLedger

ROOT = Path(__file__).resolve().parents[1]


def load_episode(ep_dir: Path) -> Episode:
    return Episode(**yaml.safe_load((ep_dir / "episode.yml").read_text(encoding="utf-8")))


def build_dir(ep: Episode) -> Path:
    d = ROOT / "build" / ep.composition
    d.mkdir(parents=True, exist_ok=True)
    return d


def cmd_validate(_):
    errors = 0
    for p in sorted(ROOT.glob("episodes/**/episode.yml")):
        try:
            ep = Episode(**yaml.safe_load(p.read_text(encoding="utf-8")))
            print(f"ok  {p.relative_to(ROOT)}  scenes={len(ep.scenes)} words={ep.words}")
        except Exception as e:  # noqa: BLE001
            errors += 1
            print(f"ERR {p.relative_to(ROOT)}: {e}")
    for p in sorted(ROOT.glob("episodes/*/evidence.yml")):
        try:
            led = EvidenceLedger(**yaml.safe_load(p.read_text(encoding="utf-8")))
            print(f"ok  {p.relative_to(ROOT)}  sources={len(led.sources)} claims={len(led.claims)}")
            # every claim referenced by an episode must exist
            ids = {c.id for c in led.claims}
            for ep_p in p.parent.glob("*/episode.yml"):
                ep = Episode(**yaml.safe_load(ep_p.read_text(encoding="utf-8")))
                missing = sorted({c for s in ep.scenes for c in s.claims} - ids)
                if missing:
                    errors += 1
                    print(f"ERR {ep_p.relative_to(ROOT)} cites unknown claims {missing}")
        except Exception as e:  # noqa: BLE001
            errors += 1
            print(f"ERR {p.relative_to(ROOT)}: {e}")
    sys.exit(1 if errors else 0)


def cmd_narrate(a):
    require_not_paused()
    from .narrate import narrate_episode

    ep_dir = Path(a.episode)
    ep = load_episode(ep_dir)
    b = build_dir(ep)
    tl = narrate_episode(ep, ep_dir, b)
    # on-screen citation chips: claim id -> short source line
    ev = ep_dir.parent / "evidence.yml"
    if ev.exists():
        led = EvidenceLedger(**yaml.safe_load(ev.read_text(encoding="utf-8")))
        src = {s.id: s for s in led.sources}
        tl["sources"] = {c.id: "; ".join(f"{src[s].publisher}{', ' + src[s].date[:4] if src[s].date else ''}" for s in c.sources[:2])
                         for c in led.claims if c.sources}
    (b / "timeline.json").write_text(json.dumps(tl, indent=1))
    # narration audio is mixed by ffmpeg later; Remotion renders the picture only
    (b / "props.json").write_text(json.dumps({"timeline": tl}))
    print(json.dumps({k: tl[k] for k in ("episode", "frames", "seconds", "narration_wall_seconds")}))


def cmd_sound(a):
    ep = load_episode(Path(a.episode))
    b = build_dir(ep)
    audio.build_stems(b)
    loud = audio.mix(b, music_db=float(ep.music.get("level_db", -24)), tp=-2.0)
    captions.write(json.loads((b / "timeline.json").read_text()), b)
    (b / "loudness.json").write_text(json.dumps(loud))
    print(json.dumps(loud))


def cmd_assemble(a):
    ep = load_episode(Path(a.episode))
    b = build_dir(ep)
    video = b / "picture.mp4"
    out = b / f"{ep.id}.mp4"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), "-i", str(b / "mix.wav"),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print(out)


def cmd_qa(a):
    ep_dir = Path(a.episode)
    ep = load_episode(ep_dir)
    b = build_dir(ep)
    video = b / f"{ep.id}.mp4"
    asr = None
    if not a.skip_asr:
        asr = captions.verify(b, b / "stem_voice.wav")
    loud = json.loads((b / "loudness.json").read_text()) if (b / "loudness.json").exists() else None
    rep = qa.run(video, ep_dir, b, ep.kind, asr=asr, loud=loud)
    every = max(2.0, rep["seconds"] / 36)
    qa.contact_sheet(video, b / "contact_sheet.jpg", every)
    tl = json.loads((b / "timeline.json").read_text())
    # one frame per scene for visual inspection, taken once the scene's animations have landed: animations
    # (callouts, chart bars, timeline years, zooms) appear on their spoken words, so wait until just after the last
    # word (but never earlier than 60 % of the scene, and never past its last frames)
    def _at(s):
        fps = tl["fps"]
        t = s["frames"] * 0.6 / fps
        ws = s.get("words") or []
        if ws:
            t = max(t, ws[-1]["s"] + 0.7)
        return s["from"] / fps + min(t, (s["frames"] - 4) / fps)
    qa.frames_at(video, b / "frames", [_at(s) for s in tl["scenes"]])
    for g in rep["gates"]:
        print(f'{g["result"]:4} {"!" if g["critical"] else " "} {g["gate"]}: {json.dumps(g["evidence"])[:160]}')
    print("critical failures:", rep["critical_failures"])


def cmd_publish_preview(a):
    from .storage import Gateway

    ep = load_episode(Path(a.episode))
    b = build_dir(ep)
    gw = Gateway()
    prefix = f"previews/{ep.id}/{a.run_id}"
    files = [b / f"{ep.id}.mp4", b / "contact_sheet.jpg", b / "captions.srt", b / "captions.vtt", b / "qa.json",
             b / "timeline.json", b / "loudness.json", b / "audit.json"] + sorted((b / "frames").glob("*.jpg")) + sorted(b.glob("thumb_*.png")) + sorted(b.glob("thumb_*.jpg")) + [b / "packaging.json"]
    manifest = []
    for f in files:
        if f.exists():
            r = gw.put(f, f"{prefix}/{f.name}")
            manifest.append(r)
            print("stored", r["key"], r.get("size"), "verified" if r.get("verified") else "skipped (same hash)")
    (b / "manifest.json").write_text(json.dumps(manifest, indent=1))
    gw.put(b / "manifest.json", f"{prefix}/manifest.json")
    link = gw.sign(prefix)
    (b / "review_link.txt").write_text(link)
    print("review link (7 days) written to build dir; not printed to public logs")


def main():
    ap = argparse.ArgumentParser(prog="studio")
    sub = ap.add_subparsers(required=True)
    sub.add_parser("validate").set_defaults(fn=cmd_validate)
    for name, fn in (("narrate", cmd_narrate), ("sound", cmd_sound), ("assemble", cmd_assemble), ("qa", cmd_qa)):
        p = sub.add_parser(name)
        p.add_argument("episode")
        if name == "qa":
            p.add_argument("--skip-asr", action="store_true")
        p.set_defaults(fn=fn)
    p = sub.add_parser("publish-preview")
    p.add_argument("episode")
    p.add_argument("--run-id", default=time.strftime("%Y%m%d-%H%M%S"))
    p.set_defaults(fn=cmd_publish_preview)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
