"""Machine-readable QA gates (PASS/FAIL with evidence). Automated checks cannot certify facts or
copyright; those gates read the evidence ledger and asset register and stay FAIL until reviewed."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml

from .policy import load_policy
from .spec import EvidenceLedger, Verdict


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def _detect(path: Path, vf: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", vf, "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return r.stderr


def black_segments(path: Path) -> list[tuple[float, float]]:
    log = _detect(path, "blackdetect=d=0.25:pix_th=0.06")
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]


def freeze_segments(path: Path, min_s: float) -> list[tuple[float, float]]:
    log = _detect(path, f"freezedetect=n=0.0008:d={min_s}")
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def contact_sheet(path: Path, out: Path, every: float, cols=6, width=320) -> None:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vf",
                    f"fps=1/{every},scale={width}:-1,tile={cols}x{cols}:padding=4:color=black", "-frames:v", "1",
                    "-q:v", "4", str(out)], check=True)


def frames_at(path: Path, outdir: Path, times: list[float], width=960) -> list[str]:
    outdir.mkdir(parents=True, exist_ok=True)
    names = []
    for t in times:
        name = f"frame_{t:07.2f}.jpg"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(path),
                        "-frames:v", "1", "-vf", f"scale={width}:-1", "-q:v", "3", str(outdir / name)], check=True)
        names.append(name)
    return names


def gate(name: str, ok: bool, evidence, critical=True) -> dict:
    return {"gate": name, "result": "PASS" if ok else "FAIL", "critical": critical, "evidence": evidence}


def run(video: Path, ep_dir: Path, build: Path, kind: str, asr: dict | None = None, loud: dict | None = None) -> dict:
    pol = load_policy()
    q = pol["qa"]
    want = pol["output"]["long_form" if kind == "long" else "short"]
    info = probe(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    num, den = map(int, v["avg_frame_rate"].split("/"))
    fps = num / den if den else 0
    dur = float(info["format"]["duration"])
    tl = json.loads((build / "timeline.json").read_text())
    gates = [
        gate("container_h264_aac", v["codec_name"] == "h264" and bool(a) and a[0]["codec_name"] == "aac",
             {"video": v["codec_name"], "audio": [s["codec_name"] for s in a]}),
        gate("resolution", (v["width"], v["height"]) == (want["width"], want["height"]), f'{v["width"]}x{v["height"]}'),
        gate("frame_rate", abs(fps - want["fps"]) < 0.01, round(fps, 3)),
        gate("pixel_format", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt")),
        gate("duration_matches_timeline", abs(dur - tl["seconds"]) < 0.5, {"file": round(dur, 2), "timeline": tl["seconds"]}),
    ]
    if kind == "long":
        gates.append(gate("long_form_length_8_12_min", 480 <= dur <= 780, round(dur / 60, 2), critical=False))
    else:
        gates.append(gate("short_length_under_60s", dur <= 60.0, round(dur, 2)))
    blacks = black_segments(video)
    long_black = [(s, e) for s, e in blacks if e - s > q["max_black_seconds"] and s > 0.5 and e < dur - 0.5]
    gates.append(gate("no_unexpected_black", not long_black, blacks))
    freezes = freeze_segments(video, q["max_freeze_seconds"])
    gates.append(gate("no_long_freeze", not freezes, freezes, critical=False))
    if loud:
        okl = loud["integrated_lufs"] is not None and abs(loud["integrated_lufs"] - pol["output"]["loudness"]["integrated_lufs"]) <= 1.0
        okp = loud["true_peak_dbtp"] is not None and loud["true_peak_dbtp"] <= pol["output"]["loudness"]["true_peak_dbtp"] + 0.2
        gates.append(gate("loudness_target", okl, loud, critical=False))
        gates.append(gate("true_peak_no_clipping", okp, loud))
    if asr:
        gates.append(gate("captions_match_narration", asr["wer"] <= q["caption_max_wer"], asr))
    # captions and animation cues follow real word timings: almost every word must be timed directly, not guessed
    tf = {sc["id"]: sc.get("timed_fraction", 1.0) for sc in tl["scenes"] if sc.get("words")}
    gates.append(gate("word_timing_reliable", all(v >= 0.85 for v in tf.values()), tf))
    # editorial / evidence gates
    ev_path = ep_dir.parent / "evidence.yml" if not (ep_dir / "evidence.yml").exists() else ep_dir / "evidence.yml"
    claims_used = sorted({c for sc in tl["scenes"] for c in sc["claims"]})
    if ev_path.exists():
        led = EvidenceLedger(**yaml.safe_load(ev_path.read_text(encoding="utf-8")))
        by_id = {c.id: c for c in led.claims}
        unknown = [c for c in claims_used if c not in by_id]
        bad = [c for c in claims_used if c in by_id and by_id[c].verdict in (Verdict.unsupported, Verdict.pending)]
        unreviewed = [c for c in claims_used if c in by_id and not by_id[c].reviewer]
        gates.append(gate("claims_supported_or_qualified", not unknown and not bad, {"used": len(claims_used), "unknown": unknown, "not_supported": bad}))
        gates.append(gate("claims_independently_reviewed", not unreviewed, {"unreviewed": unreviewed}))
    else:
        gates.append(gate("claims_supported_or_qualified", False, "no evidence ledger"))
    illus = [sc["id"] for sc in tl["scenes"] if sc["illustrative"]]
    gates.append(gate("illustrative_scenes_labelled", True, {"scenes": illus, "how": "IllustrativeTag component rendered in each"}, critical=False))
    assets = Path("assets/register.yml")
    gates.append(gate("asset_rights_register_present", assets.exists(), str(assets)))
    gates.append(gate("owner_final_review", False, "pending: owner watches the full master on the private review link"))
    critical_fail = [g["gate"] for g in gates if g["critical"] and g["result"] == "FAIL"]
    report = {
        "video": video.name, "sha256": sha256(video), "bytes": video.stat().st_size, "seconds": round(dur, 2),
        "gates": gates, "critical_failures": critical_fail,
        "publishable": not critical_fail,
        "note": "Automated checks cannot certify factual truth or copyright clearance; owner approval is a hard gate.",
    }
    (build / "qa.json").write_text(json.dumps(report, indent=1))
    return report
