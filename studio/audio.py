"""Original sound: procedural music bed, synthesised effects, and the final mix.

Everything here is generated from code, so the studio owns it outright (no licence to track).
Mix target: about -14 LUFS integrated, true peak <= -1 dBTP (editorial target, not a YouTube rule).
"""
from __future__ import annotations

import json
import subprocess
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, lfilter

SR = 48000

MOODS = {
    # (root midi, chord intervals per bar, bar seconds, brightness)
    "curious": (50, [[0, 7, 10, 14, 17], [-4, 3, 7, 11, 14], [3, 7, 10, 14, 19], [-2, 5, 9, 12, 16]], 6.0, 0.35),
    "wonder": (52, [[0, 7, 11, 14, 18], [-3, 4, 7, 11, 16], [5, 9, 12, 16, 19], [2, 7, 9, 14, 17]], 7.0, 0.45),
    "tension": (45, [[0, 7, 12, 15], [1, 8, 13, 16], [0, 7, 10, 15], [-2, 5, 10, 13]], 5.0, 0.25),
}


def _mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def _reverb_ir(seconds=2.8, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t / (seconds / 5.5))[:, None]
    ir[:, 0] = _lowpass(ir[:, 0], 5000)
    ir[:, 1] = _lowpass(ir[:, 1], 5000)
    return ir / np.abs(ir).max()


def music_bed(seconds: float, mood: str = "curious", seed: int = 1) -> np.ndarray:
    root, prog, bar, bright = MOODS.get(mood, MOODS["curious"])
    rng = np.random.default_rng(seed)
    n = int(seconds * SR) + SR
    out = np.zeros((n, 2))
    t_all = np.arange(n) / SR
    nbars = int(np.ceil(seconds / bar)) + 1
    for b in range(nbars):
        chord = prog[b % len(prog)]
        s0 = int(b * bar * SR)
        if s0 >= n:
            break
        ln = int(bar * 1.6 * SR)  # overlap for legato
        seg = np.arange(ln) / SR
        env = np.minimum(1, seg / 1.8) * np.exp(-np.maximum(0, seg - bar) / 0.8)
        for k, iv in enumerate(chord):
            f = _mtof(root + iv)
            for ch, det in ((0, -0.08), (1, 0.08)):
                ph = 2 * np.pi * f * (1 + det / 100) * seg + rng.uniform(0, 6.28)
                # soft "pad": fundamental + a couple of gentle partials
                w = np.sin(ph) + 0.28 * np.sin(2 * ph + 0.3) + 0.12 * np.sin(3 * ph + 1.1)
                lvl = 0.06 / (1 + 0.35 * k)
                e = min(n, s0 + ln) - s0
                out[s0 : s0 + e, ch] += (w * env * lvl)[:e]
        # sub note
        f = _mtof(root + chord[0] - 12)
        e = min(n, s0 + ln) - s0
        sub = np.sin(2 * np.pi * f * seg)[:e] * env[:e] * 0.07
        out[s0 : s0 + e] += sub[:, None]
        # sparse pluck arpeggio (gives a sense of motion without distraction)
        step = bar / 8
        for i in range(8):
            if rng.random() > 0.55:
                continue
            note = root + 12 + chord[rng.integers(1, len(chord))]
            p0 = s0 + int(i * step * SR)
            pl = int(1.4 * SR)
            if p0 + pl > n:
                continue
            ts = np.arange(pl) / SR
            pluck = np.sin(2 * np.pi * _mtof(note) * ts) * np.exp(-ts / 0.35) * 0.035 * bright
            pan = rng.uniform(0.3, 0.7)
            out[p0 : p0 + pl, 0] += pluck * (1 - pan)
            out[p0 : p0 + pl, 1] += pluck * pan
    for ch in range(2):
        out[:, ch] = _lowpass(out[:, ch], 2200 + 3000 * bright)
    ir = _reverb_ir()
    wet = np.stack([fftconvolve(out[:, 0], ir[:, 0])[:n], fftconvolve(out[:, 1], ir[:, 1])[:n]], axis=1)
    mix = 0.55 * out + 0.45 * wet / max(1e-9, np.abs(wet).max()) * np.abs(out).max()
    mix = mix[: int(seconds * SR)]
    fade = int(min(3.0, seconds / 4) * SR)
    mix[:fade] *= np.linspace(0, 1, fade)[:, None]
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return (mix / max(1e-9, np.abs(mix).max()) * 0.5).astype("float32")


def sfx(kind: str) -> np.ndarray:
    rng = np.random.default_rng(zlib.crc32(kind.encode()))
    if kind == "whoosh":
        n = int(0.7 * SR); t = np.arange(n) / SR
        x = rng.standard_normal(n)
        cut = 300 + 5000 * np.sin(np.pi * t / t[-1]) ** 2
        y = np.zeros(n)
        for i in range(0, n, 256):  # time-varying low-pass in blocks
            y[i : i + 256] = _lowpass(x[i : i + 256], cut[i])
        y *= np.sin(np.pi * t / t[-1]) ** 2 * 0.5
    elif kind == "tick":
        n = int(0.06 * SR); t = np.arange(n) / SR
        y = (np.sin(2 * np.pi * 2400 * t) + 0.5 * rng.standard_normal(n)) * np.exp(-t / 0.006) * 0.6
    elif kind == "beep":  # generic two-tone confirmation (not any scheme's sonic brand)
        n = int(0.32 * SR); t = np.arange(n) / SR
        f = np.where(t < 0.14, 1568, 2093)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.005) * np.exp(-np.maximum(0, t - 0.25) / 0.02) * 0.45
    elif kind == "pop":
        n = int(0.12 * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t / 0.03) * 0.5
    elif kind == "riser":
        n = int(1.6 * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (200 * t + 300 * t**2)) * (t / t[-1]) ** 2 * 0.25 + _lowpass(rng.standard_normal(n), 3000) * (t / t[-1]) ** 3 * 0.15
    elif kind == "thud":
        n = int(0.5 * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (70 - 30 * t) * t) * np.exp(-t / 0.12) * 0.8
    else:
        y = np.zeros(1)
    return np.stack([y, y], axis=1).astype("float32")


def _place(track: np.ndarray, clip: np.ndarray, t: float, gain=1.0):
    i = int(t * SR)
    if i >= len(track):
        return
    e = min(len(track), i + len(clip))
    track[i:e] += clip[: e - i] * gain


def _resample(x: np.ndarray, sr_in: int) -> np.ndarray:
    if sr_in == SR:
        return x
    n_out = int(len(x) * SR / sr_in)
    return np.interp(np.linspace(0, len(x) - 1, n_out), np.arange(len(x)), x).astype("float32")


MUSIC_DIR = Path(__file__).resolve().parents[1] / "assets" / "music"


def library_bed(seconds: float, track: str, xfade: float = 2.0) -> np.ndarray:
    """An approved library track (assets/music/<track>.mp3, generated in the lab with ACE-Step 1.5, MIT), looped with
    equal-power crossfades to the episode length, 0.4 s fade-in and 2.5 s fade-out."""
    src = MUSIC_DIR / f"{track}.mp3"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    a = np.frombuffer(raw, "float32").reshape(-1, 2).copy()
    n, x = int(seconds * SR) + SR, int(xfade * SR)
    out = a.copy()
    while len(out) < n:
        k = np.linspace(0, np.pi / 2, x)[:, None]
        tail, head = out[-x:] * np.cos(k), a[:x] * np.sin(k)
        out = np.concatenate([out[:-x], tail + head, a[x:]])
    out = out[:n]
    fi, fo = int(0.4 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]
    end = int(seconds * SR)
    out[max(0, end - fo):end] *= np.linspace(1, 0, min(fo, end))[:, None]
    out[end:] = 0
    return out[: int(seconds * SR)].astype("float32")


def build_stems(build: Path) -> dict:
    tl = json.loads((build / "timeline.json").read_text())
    fps, total = tl["fps"], tl["seconds"]
    n = int(total * SR) + SR
    voice = np.zeros((n, 2), "float32")
    fx = np.zeros((n, 2), "float32")
    for sc in tl["scenes"]:
        start = sc["from"] / fps
        a, sr = sf.read(build / sc["audio"], dtype="float32")
        a = _resample(a if a.ndim == 1 else a.mean(1), sr)
        _place(voice, np.stack([a, a], 1), start + sc["voice_start"])
        rate = sc["props"].get("ticks")
        if rate:  # regular escapement ticks for the whole scene (displayed rate, i.e. slowed)
            k, step = 0, 1.0 / float(rate)
            while k * step < sc["seconds"] - 0.3:
                _place(fx, sfx("tick"), start + 0.3 + k * step, 0.35)
                k += 1
        for cue, kind in (sc["props"].get("sfx") or {}).items():
            if cue in sc["cues"]:
                _place(fx, sfx(kind), start + sc["cues"][cue], 0.5)
            elif cue == "start":
                _place(fx, sfx(kind), start, 0.5)
    m = tl.get("music") or {}
    bed = library_bed(total, m["track"]) if m.get("track") else music_bed(total, m.get("mood", "curious"), int(m.get("seed", 1)))
    sf.write(build / "stem_voice.wav", voice[: int(total * SR)], SR)
    sf.write(build / "stem_fx.wav", fx[: int(total * SR)], SR)
    sf.write(build / "stem_music.wav", bed, SR)
    return {"seconds": total}


def _ff(args: list[str]) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return r.stderr


def mix(build: Path, music_db: float = -22.0, lufs=-14.0, tp=-1.0, lra=11) -> dict:
    """Duck music under the voice, sum, then two-pass loudnorm."""
    pre = build / "mix_pre.wav"
    graph = (
        f"[2:a]volume={music_db}dB[m];[0:a]asplit=2[v][key];"
        "[m][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
        "[v][md][1:a]amix=inputs=3:normalize=0:duration=longest[out]"
    )
    _ff(["-y", "-i", str(build / "stem_voice.wav"), "-i", str(build / "stem_fx.wav"), "-i", str(build / "stem_music.wav"),
         "-filter_complex", graph, "-map", "[out]", "-ar", str(SR), str(pre)])
    log = _ff(["-i", str(pre), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"])
    meas = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    out = build / "mix.wav"
    _ff(["-y", "-i", str(pre), "-af",
         f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
         f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true",
         "-ar", str(SR), str(out)])
    pre.unlink(missing_ok=True)
    return measure(out)


def measure(path: Path) -> dict:
    log = _ff(["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = log[log.rfind("Summary:"):]
    def grab(label):
        for line in tail.splitlines():
            if line.strip().startswith(label):
                try:
                    return float(line.split(":")[1].split()[0])
                except ValueError:
                    return None
    return {"integrated_lufs": grab("I:"), "lra": grab("LRA:"), "true_peak_dbtp": grab("Peak:")}
