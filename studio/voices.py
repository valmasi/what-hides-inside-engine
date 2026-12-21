"""Narration engines beyond Kokoro: expressive open-source voices, verified and timed sentence by sentence.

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

Each sentence is generated, trimmed and then transcribed back with faster-whisper (MIT). A sentence whose
transcript doesn't match its script (or whose pace is implausible) is regenerated with a new seed, keeping the best
take. Word timings come from each sentence's own transcript plus its known offset, so one difficult sentence can
never drag the rest of the captions and animation cues out of sync; if a sentence can't be matched word by word,
its words are spread over that sentence's own audio only.
"""
from __future__ import annotations

import difflib
import os
import re

import numpy as np

SR = 24000
_models: dict = {}
MIN_SIM, RETRIES = 0.82, 3
_norm = re.compile(r"[^a-z0-9 ]")


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out: list[str] = []
    for p in parts:
        if out and len(p) < 18:  # glue very short fragments ("Beep.") to the previous sentence
            out[-1] += " " + p
        else:
            out.append(p)
    return [p for p in out if p]


def _resample_to(x: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return np.asarray(x, dtype="float32")
    from math import gcd
    from scipy.signal import resample_poly

    g = gcd(sr_in, sr_out)
    return resample_poly(x, sr_out // g, sr_in // g).astype("float32")


def _trim(c: np.ndarray, sr: int) -> np.ndarray:
    c = np.asarray(c, dtype="float32").reshape(-1)
    nz = np.flatnonzero(np.abs(c) > 0.01)
    return c[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)] if nz.size else c


def _torch_threads():
    import torch

    torch.set_num_threads(os.cpu_count() or 4)
    return torch


def _words(s: str) -> list[str]:
    return [w for w in _norm.sub(" ", s.lower().replace("'", "")).split() if w]


def _whisper(model_size: str = "small.en"):
    if ("wh", model_size) not in _models:
        from faster_whisper import WhisperModel

        _models[("wh", model_size)] = WhisperModel(model_size, device="cpu", compute_type="int8")
    return _models[("wh", model_size)]


def _transcribe(audio24: np.ndarray, prompt: str) -> tuple[str, list[tuple[str, float, float]]]:
    a16 = _resample_to(audio24, SR, 16000)  # faster-whisper expects 16 kHz arrays
    segs, _ = _whisper().transcribe(a16, language="en", word_timestamps=True, beam_size=5, initial_prompt=prompt[:400],
                                    vad_filter=False, condition_on_previous_text=False)
    words = [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in (s.words or [])]
    return " ".join(w for w, _, _ in words), words


def _score(sentence: str, audio24: np.ndarray, heard: str) -> float:
    sim = difflib.SequenceMatcher(None, _words(sentence), _words(heard)).ratio()
    n = max(1, len(_words(sentence)))
    pace = len(audio24) / SR / n  # seconds per word; natural speech here is roughly 0.22-0.6
    return sim if 0.16 <= pace <= 0.8 else sim * 0.5


# ---------------------------------------------------------------- engines (return list of (wav, sr), one per sentence)
def _chatterbox_gen(sents: list[str], cfg: dict, seed: int):
    torch = _torch_threads()
    if "cb" not in _models:
        from chatterbox.tts import ChatterboxTTS

        _models["cb"] = ChatterboxTTS.from_pretrained(device="cpu")
    m = _models["cb"]
    torch.manual_seed(seed)
    return [(m.generate(s, exaggeration=float(cfg.get("exaggeration", 0.7)), cfg_weight=float(cfg.get("cfg_weight", 0.3)),
                        temperature=float(cfg.get("temperature", 0.8))).squeeze(0).numpy(), m.sr) for s in sents]


def _qwen_gen(sents: list[str], cfg: dict, seed: int, design: bool):
    torch = _torch_threads()
    from qwen_tts import Qwen3TTSModel

    mid = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign" if design else "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"
    if mid not in _models:
        for k in [k for k in _models if isinstance(k, str) and k.startswith("Qwen/")]:
            del _models[k]
        _models[mid] = Qwen3TTSModel.from_pretrained(mid, device_map="cpu", dtype=torch.float32)
    m = _models[mid]
    torch.manual_seed(seed)
    n = len(sents)
    if design:
        wavs, sr = m.generate_voice_design(text=sents, language=["English"] * n, instruct=[cfg["design"]] * n)
    else:
        wavs, sr = m.generate_custom_voice(text=sents, language=["English"] * n, speaker=[cfg.get("speaker", "Ryan")] * n,
                                           instruct=[cfg.get("style", "")] * n)
    return [(w, sr) for w in wavs]


def _gemini_gen(sents: list[str], cfg: dict, seed: int):
    """Gemini TTS (owner 2026-12-18: 'make the voices more natural'): one take per passage, natural prosody.
    Key: GEMINI_API_KEY. Model/voice/style from the episode's voice_engine block."""
    import base64
    import io
    import json
    import time
    import urllib.error
    import urllib.request

    import soundfile as sf

    out = []
    for s in sents:
        body = {"model": cfg.get("model", "gemini-3.8-flash-tts"),
                "input": [{"type": "user_input", "content": [{"type": "text", "text": s,
                           "annotations": [{"type": "speech_metadata", "style": cfg.get("style", "")}]}]}],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": cfg.get("voice", "Charon")}]}}
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", method="POST",
                                     data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    d = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                    raise
                time.sleep(15 * (attempt + 1))
        data = [c["data"] for st in d.get("steps", []) for c in st.get("content", []) if c.get("type") == "audio"]
        raw = base64.b64decode(data[-1])
        if raw[:4] == b"RIFF":
            a, sr = sf.read(io.BytesIO(raw), dtype="float32")
            a = a.mean(axis=1) if a.ndim > 1 else a
        else:  # raw 16-bit PCM, 24 kHz mono
            a, sr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768, 24000
        out.append((a, sr))
    return out


def _gen(sents: list[str], cfg: dict, seed: int):
    eng = cfg["engine"]
    if eng == "gemini":
        try:
            return _gemini_gen(sents, cfg, seed)
        except Exception as e:  # noqa: BLE001 - never lose a render to the voice service: use the open-source voice
            print(f"::warning::Gemini voice unavailable ({type(e).__name__}); using the open-source voice")
            return _qwen_gen(sents, {"design": cfg.get("fallback_design", "A calm British documentary narrator.")}, seed, design=True)
    if eng == "chatterbox":
        return _chatterbox_gen(sents, cfg, seed)
    if eng in ("qwen-design", "qwen-preset"):
        return _qwen_gen(sents, cfg, seed, design=eng == "qwen-design")
    raise ValueError(f"Unknown voice engine {eng!r}")


def _spread(sentence: str, dur: float) -> list[tuple[str, float, float]]:
    ws = sentence.split()
    total = sum(max(1, len(w)) for w in ws) or 1
    t, out = 0.0, []
    for w in ws:
        d = dur * max(1, len(w)) / total
        out.append((w, t, t + d))
        t += d
    return out


def _relabel(sentence: str, heard: list[tuple[str, float, float]]) -> list[tuple[str, float, float]]:
    """The checker often spells a correctly spoken word differently ('sowed' for 'sewed', 'ten' for '10'). Where the same
    number of words was heard between two matching stretches, each keeps its own measured time under the script's
    spelling. Missing or extra words are left alone, so the word-timing gate still catches real gaps."""
    want = [(w, "".join(_words(w))) for w in sentence.split()]
    want = [x for x in want if x[1]]
    out = list(heard)
    sm = difflib.SequenceMatcher(None, [k for _, k in want], ["".join(_words(w)) for w, _, _ in heard], autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "replace" and i2 - i1 == j2 - j1 <= 3:
            for i, j in zip(range(i1, i2), range(j1, j2)):
                out[j] = (want[i][0], heard[j][1], heard[j][2])
    return out


def synth(text: str, cfg: dict) -> tuple[np.ndarray, list[tuple[str, float, float]]]:
    # Gemini reads a whole passage in one take (natural flow across sentences); the others go sentence by sentence
    sents = [re.sub(r"\s+", " ", text).strip()] if cfg.get("engine") == "gemini" else _sentences(text)
    base = int(cfg.get("seed", 7))
    takes = [_resample_to(_trim(w, sr), sr, SR) for w, sr in _gen(sents, cfg, base)]
    best: list[tuple[float, np.ndarray, list]] = []
    for i, (s, a) in enumerate(zip(sents, takes)):
        heard, words = _transcribe(a, s)
        cand = (_score(s, a, heard), a, words)
        tries = 0
        while cand[0] < MIN_SIM and tries < RETRIES:
            tries += 1
            w2, sr2 = _gen([s], cfg, base + 101 * tries + i)[0]
            a2 = _resample_to(_trim(w2, sr2), sr2, SR)
            h2, words2 = _transcribe(a2, s)
            c2 = (_score(s, a2, h2), a2, words2)
            print(f"voice: sentence {i + 1} score {cand[0]:.2f} -> retry {tries}: {c2[0]:.2f}")
            if c2[0] > cand[0]:
                cand = c2
        if cand[0] < MIN_SIM:
            print(f"::warning::voice: sentence {i + 1} best score {cand[0]:.2f} after {RETRIES} retries")
        best.append(cand)

    gap = np.zeros(int(SR * float(cfg.get("gap", 0.16))), "float32")
    audio_parts, tokens, offset = [], [], 0.0
    for i, (s, (score, a, words)) in enumerate(zip(sents, best)):
        dur = len(a) / SR
        matched = difflib.SequenceMatcher(None, _words(s), _words(" ".join(w for w, _, _ in words))).ratio() if words else 0.0
        local = _relabel(s, words) if matched >= 0.7 else _spread(s, dur)  # fall back inside this sentence only
        tokens += [(w, offset + t0, offset + t1) for w, t0, t1 in local]
        audio_parts.append(a)
        offset += dur
        if i < len(sents) - 1:
            audio_parts.append(gap)
            offset += len(gap) / SR
    audio = np.concatenate(audio_parts) if audio_parts else np.zeros(1, "float32")
    peak = float(np.abs(audio).max()) or 1.0
    return (audio / peak * 0.89).astype("float32"), tokens
