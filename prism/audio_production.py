"""Opt-in adult narrator and original instrumental bed; offline and fail-closed."""
import base64
import hashlib
import re
import subprocess
from pathlib import Path

import numpy as np

PROFILE = "adult-energetic-v1"
SR = 24000
ASSETS = Path(__file__).resolve().parent / "audio_assets"

def profile(ep):
    if "audio_profile" not in ep:
        return None
    if ep["audio_profile"] != PROFILE:
        raise ValueError("Unknown audio profile")
    return PROFILE

def speed(stage):
    # Native Kokoro pacing, not pitch shifting or post-stretching.
    return {"hook": 1.10, "reveal": 1.10, "takeaway": 1.07}.get(stage, 1.085)

def adult_take(samples):
    x = np.asarray(samples, dtype=np.float32)
    if x.ndim != 1 or not np.isfinite(x).all() or len(x) < SR // 2:
        raise ValueError("Invalid adult voice")
    x = x.copy()
    x -= x.mean()
    active = np.flatnonzero(np.abs(x) > .007)
    if not active.size:
        raise ValueError("No adult narration detected")
    # Preserve onset and ending consonants; don't change pitch or tempo.
    x = x[max(0, active[0] - 1100):min(len(x), active[-1] + 1600)]
    rms = np.sqrt(np.mean(x*x))
    if not .5 < len(x)/SR < 6.5 or rms < .006:
        raise ValueError("Invalid adult narration duration or level")
    x *= min(.79 / np.max(np.abs(x)), .125 / rms)
    return x

def synthesize(voice, words, stage):
    x, sr = voice.create(words, voice="bm_george", speed=speed(stage), lang="en-gb")
    if sr != SR:
        raise ValueError("Wrong voice sample rate")
    return adult_take(x)

def load_bed(asset_dir=ASSETS):
    asset_dir = Path(asset_dir)
    f, h = asset_dir/"bright-groove.ogg.b64", asset_dir/"bright-groove.sha256"
    if not f.is_file() or not h.is_file() or f.stat().st_size > 850000:
        raise ValueError("Missing or invalid approved original music asset")
    digest = h.read_text(encoding="ascii").strip()
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid soundtrack hash")
    raw = base64.b64decode(b"".join(f.read_bytes().split()), validate=True)
    if hashlib.sha256(raw).hexdigest() != digest or not raw.startswith(b"OggS"):
        raise ValueError("Original music asset hash/format mismatch")
    pcm = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-xerror",
        "-i","pipe:0","-map","0:a:0","-ac","1","-ar",str(SR),
        "-f","f32le","pipe:1"],input=raw,timeout=30)
    data = np.frombuffer(pcm, dtype="<f4").copy()
    if not 59*SR <= len(data) <= 61*SR or not np.isfinite(data).all():
        raise ValueError("Wrong recorded music duration")
    return data

def mix_bed(bed, offsets, fps, takes, preview=False):
    """Build exactly one music stem. No synthetic music or old electronic cues."""
    if len(offsets) != len(takes)+1 or offsets[0] != 0 or any(a>=b for a,b in zip(offsets,offsets[1:])):
        raise ValueError("Invalid soundtrack timing")
    total = round(offsets[-1]*SR/fps)
    if total > len(bed) or total < SR:
        raise ValueError("Soundtrack doesn't cover complete video")
    music = np.asarray(bed[:total], dtype=np.float32).copy()
    rms = np.sqrt(np.mean(music*music))
    if not np.isfinite(music).all() or rms < .005:
        raise ValueError("Silent or invalid original music")
    music *= min(.048/rms, .16/np.max(np.abs(music)))
    env = np.ones(total,dtype=np.float32)
    if not preview:
        for a,b,x in zip(offsets,offsets[1:],takes):
            start = round(a*SR/fps)+1200
            end = start+len(x)
            if end > round(b*SR/fps) or not np.isfinite(x).all():
                raise ValueError("Adult narration crosses the cut")
            pre = max(0,start-int(.075*SR))
            post = min(total,end+int(.20*SR))
            env[pre:start] = np.minimum(env[pre:start],np.linspace(1,.52,start-pre))
            env[start:end] = np.minimum(env[start:end],.52)
            env[end:post] = np.minimum(env[end:post],np.linspace(.52,1,post-end))
    music *= env
    fade_in, fade_out = int(.10*SR),int(.42*SR)
    music[:fade_in] *= np.linspace(0,1,fade_in)
    music[-fade_out:] *= np.linspace(1,0,fade_out)
    return music

def combine(bed,offsets,fps,takes,preview=False):
    mix = mix_bed(bed,offsets,fps,takes,preview)
    if not preview:
        for a,x in zip(offsets,takes):
            pos=round(a*SR/fps)+1200
            mix[pos:pos+len(x)] += x
    if not np.isfinite(mix).all() or np.max(np.abs(mix)) > 1.0:
        raise ValueError("Adult soundtrack peak exceeded safe range")
    return mix
