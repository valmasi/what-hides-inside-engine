"""Narration: Kokoro-82M (Apache-2.0) British English, per scene, cached by content hash.

Produces build/<episode>/narration/<scene>.wav (24 kHz mono) and build/<episode>/timeline.json,
which drives both the animation (scene lengths, cue times) and the captions (word timings).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from .align import Word, align, cue_times, proportional, split_display, spoken_text
from .policy import load_policy
from .spec import Episode

SR = 24000
CACHE = Path(os.environ.get("STUDIO_CACHE", ".cache")) / "tts"
_pipeline = None


def _kokoro():
    global _pipeline
    if _pipeline is None:
        from kokoro import KPipeline  # imported lazily: heavy

        pol = load_policy()
        _pipeline = KPipeline(lang_code=pol["voice"]["lang_code"], repo_id="hexgrad/Kokoro-82M")
    return _pipeline


def synth(text: str, voice: str, speed: float, engine_cfg: dict | None = None) -> tuple[np.ndarray, list[tuple[str, float, float]]]:
    """Return audio and token timings (absolute seconds). `engine_cfg` (config voice block) selects a non-Kokoro engine."""
    eng = (engine_cfg or {}).get("engine", "kokoro")
    ident = f"kokoro-82M|{voice}|{speed}" if eng == "kokoro" else "rev3|" + json.dumps(engine_cfg, sort_keys=True)  # rev3: heard-differently words keep their real timing
    key = hashlib.sha256(f"{ident}|{text}".encode()).hexdigest()[:24]
    CACHE.mkdir(parents=True, exist_ok=True)
    wav, js = CACHE / f"{key}.wav", CACHE / f"{key}.json"
    if wav.exists() and js.exists():
        audio, _ = sf.read(wav, dtype="float32")
        return audio, [tuple(t) for t in json.loads(js.read_text())]
    if eng != "kokoro":
        from .voices import synth as expressive

        audio, tokens = expressive(text, engine_cfg)
        sf.write(wav, audio, SR)
        js.write_text(json.dumps(tokens))
        return audio, tokens
    pipe = _kokoro()
    chunks, tokens, offset = [], [], 0.0
    for r in pipe(text, voice=voice, speed=speed, split_pattern=r"\n+"):
        a = r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio)
        for t in r.tokens or []:
            if getattr(t, "start_ts", None) is not None:
                tokens.append((t.text, offset + t.start_ts, offset + t.end_ts))
        chunks.append(a)
        offset += len(a) / SR
    audio = np.concatenate(chunks).astype("float32") if chunks else np.zeros(1, "float32")
    sf.write(wav, audio, SR)
    js.write_text(json.dumps(tokens))
    return audio, tokens


def narrate_episode(ep: Episode, ep_dir: Path, out: Path) -> dict:
    pol = load_policy()
    vcfg = dict(pol["voice"])
    if ep.voice_engine:
        vcfg.update(ep.voice_engine)
    voice = ep.voice or vcfg.get("default_voice", "bf_emma")
    speed = ep.speed or vcfg.get("speed", 1.0)
    (out / "narration").mkdir(parents=True, exist_ok=True)
    fps = ep.fps
    scenes, frame, t_start = [], 0, time.time()
    for sc in ep.scenes:
        words, cue_idx = split_display(sc.narration, ep.pronunciations)
        if words:
            audio, tokens = synth(spoken_text(words), voice, speed, vcfg)
            dur = len(audio) / SR
            align(words, tokens) if tokens else proportional(words, dur)
            timed = getattr(align, "coverage", 1.0) if tokens else 0.0
        else:
            audio, dur, timed = np.zeros(1, "float32"), 0.0, 1.0
        sf.write(out / "narration" / f"{sc.id}.wav", audio, SR)
        total = max(sc.pad_before + dur + sc.pad_after, sc.min_seconds)
        nframes = int(math.ceil(total * fps))
        shift = sc.pad_before
        scenes.append({
            "id": sc.id,
            "component": sc.component,
            "from": frame,
            "frames": nframes,
            "seconds": round(nframes / fps, 3),
            "audio": f"narration/{sc.id}.wav",
            "voice_start": shift,
            "voice_seconds": round(dur, 3),
            "words": [{"w": w.text, "s": round(w.start + shift, 3), "e": round(w.end + shift, 3)} for w in words],
            "cues": {k: round(v + shift, 3) for k, v in cue_times(words, cue_idx, dur).items()},
            "timed_fraction": round(timed, 3),
            "claims": sc.claims,
            "illustrative": sc.illustrative,
            "props": sc.props,
        })
        frame += nframes
    tl = {
        "episode": ep.id, "composition": ep.composition, "kind": ep.kind,
        "fps": fps, "width": ep.width, "height": ep.height,
        "frames": frame, "seconds": round(frame / fps, 3),
        "voice": voice if vcfg.get("engine", "kokoro") == "kokoro" else vcfg, "speed": speed,
        "engine": "kokoro-82M" if vcfg.get("engine", "kokoro") == "kokoro" else vcfg["engine"],
        "narration_wall_seconds": round(time.time() - t_start, 1),
        "music": ep.music, "scenes": scenes,
    }
    (out / "timeline.json").write_text(json.dumps(tl, indent=1))
    return tl
