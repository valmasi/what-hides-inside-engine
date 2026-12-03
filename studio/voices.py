"""Narration engines beyond Kokoro: expressive open-source voices, timed with faster-whisper word timestamps.

config/studio.yml `voice:` selects one, e.g.
    engine: chatterbox            # MIT. Built-in voice; exaggeration/cfg_weight set the energy
    exaggeration: 0.7
    cfg_weight: 0.3
or
    engine: qwen-design           # Apache-2.0 Qwen3-TTS VoiceDesign: a voice described in words (no real person cloned)
    design: "A warm, energetic young British man ..."
or
    engine: qwen-preset           # Apache-2.0 Qwen3-TTS CustomVoice preset speaker + style instruction
    speaker: Ryan
    style: "Energetic, upbeat and friendly ..."

Text is generated sentence by sentence (better prosody, bounded memory), joined with short natural gaps,
resampled to 24 kHz mono and then aligned word by word with faster-whisper so captions and animation cues
follow the real speech.
"""
from __future__ import annotations

import os
import re

import numpy as np

SR = 24000
_models: dict = {}


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out: list[str] = []
    for p in parts:
        if out and len(p) < 18:  # glue very short fragments ("Beep.") to the previous sentence
            out[-1] += " " + p
        else:
            out.append(p)
    return [p for p in out if p]


def _resample(x: np.ndarray, sr: int) -> np.ndarray:
    if sr == SR:
        return x.astype("float32")
    from scipy.signal import resample_poly
    from math import gcd

    g = gcd(sr, SR)
    return resample_poly(x, SR // g, sr // g).astype("float32")


def _resample_to(x: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    from math import gcd
    from scipy.signal import resample_poly

    g = gcd(sr_in, sr_out)
    return resample_poly(x, sr_out // g, sr_in // g).astype("float32")


def _join(chunks: list[np.ndarray], sr: int, gap: float) -> np.ndarray:
    pause = np.zeros(int(sr * gap), "float32")
    out = []
    for i, c in enumerate(chunks):
        c = np.asarray(c, dtype="float32").reshape(-1)
        # trim leading/trailing near-silence so the gaps stay consistent
        nz = np.flatnonzero(np.abs(c) > 0.01)
        if nz.size:
            c = c[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
        out.append(c)
        if i < len(chunks) - 1:
            out.append(pause)
    return np.concatenate(out) if out else np.zeros(1, "float32")


def _torch_threads():
    import torch

    torch.set_num_threads(os.cpu_count() or 4)
    return torch


def chatterbox(text: str, cfg: dict) -> np.ndarray:
    _torch_threads()
    if "cb" not in _models:
        from chatterbox.tts import ChatterboxTTS

        _models["cb"] = ChatterboxTTS.from_pretrained(device="cpu")
    m = _models["cb"]
    chunks = [m.generate(s, exaggeration=float(cfg.get("exaggeration", 0.7)), cfg_weight=float(cfg.get("cfg_weight", 0.3)),
                         temperature=float(cfg.get("temperature", 0.8))).squeeze(0).numpy() for s in _sentences(text)]
    return _resample(_join(chunks, m.sr, float(cfg.get("gap", 0.16))), m.sr)


def qwen(text: str, cfg: dict, design: bool) -> np.ndarray:
    torch = _torch_threads()
    from qwen_tts import Qwen3TTSModel

    mid = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign" if design else "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"
    if mid not in _models:
        _models.clear()
        _models[mid] = Qwen3TTSModel.from_pretrained(mid, device_map="cpu", dtype=torch.float32)
    m = _models[mid]
    sents = _sentences(text)
    n = len(sents)
    if design:
        wavs, sr = m.generate_voice_design(text=sents, language=["English"] * n, instruct=[cfg["design"]] * n)
    else:
        wavs, sr = m.generate_custom_voice(text=sents, language=["English"] * n, speaker=[cfg.get("speaker", "Ryan")] * n,
                                           instruct=[cfg.get("style", "")] * n)
    return _resample(_join(list(wavs), sr, float(cfg.get("gap", 0.16))), sr)


def word_times(audio: np.ndarray, text: str, model_size: str = "small.en") -> list[tuple[str, float, float]]:
    """Word timestamps of the generated speech (faster-whisper, MIT), prompted with the script for spelling."""
    if ("wh", model_size) not in _models:
        from faster_whisper import WhisperModel

        _models[("wh", model_size)] = WhisperModel(model_size, device="cpu", compute_type="int8")
    wm = _models[("wh", model_size)]
    a16 = _resample_to(audio, SR, 16000)  # faster-whisper expects 16 kHz arrays
    segs, _ = wm.transcribe(a16, language="en", word_timestamps=True, beam_size=5,
                            initial_prompt=text[:800], vad_filter=False)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in (s.words or [])]


def synth(text: str, cfg: dict) -> tuple[np.ndarray, list[tuple[str, float, float]]]:
    eng = cfg["engine"]
    if eng == "chatterbox":
        audio = chatterbox(text, cfg)
    elif eng in ("qwen-design", "qwen-preset"):
        audio = qwen(text, cfg, design=eng == "qwen-design")
    else:
        raise ValueError(f"Unknown voice engine {eng!r}")
    peak = float(np.abs(audio).max()) or 1.0
    audio = (audio / peak * 0.89).astype("float32")
    return audio, word_times(audio, text)
