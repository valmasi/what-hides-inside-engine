"""Captions from the approved script (display words + TTS timings), verified by an independent
speech-to-text pass (faster-whisper) so a narration that drifted from the script is caught."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .align import norm


def _ts(t: float, sep=",") -> str:
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s - int(s)) * 1000)):03d}"


def cues(timeline: dict, max_chars=42, max_lines=2, max_dur=6.0) -> list[tuple[float, float, str]]:
    """Group words into readable caption cues; break at sentence ends and length limits."""
    fps = timeline["fps"]
    out = []
    for sc in timeline["scenes"]:
        base = sc["from"] / fps
        buf, start = [], None
        for i, w in enumerate(sc["words"]):
            if start is None:
                start = base + w["s"]
            buf.append(w)
            text = " ".join(x["w"] for x in buf)
            end_sentence = bool(re.search(r"[.!?]['\"”’)]?$", w["w"]))
            nxt = sc["words"][i + 1] if i + 1 < len(sc["words"]) else None
            too_long = nxt is not None and len(text) + 1 + len(nxt["w"]) > max_chars * max_lines
            too_slow = base + w["e"] - start > max_dur
            if end_sentence or too_long or too_slow or nxt is None:
                out.append((start, base + w["e"] + 0.05, _wrap(text, max_chars)))
                buf, start = [], None
    # no overlaps
    for i in range(len(out) - 1):
        if out[i][1] > out[i + 1][0]:
            out[i] = (out[i][0], out[i + 1][0] - 0.01, out[i][2])
    return out


def _wrap(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    words, best = text.split(), None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        score = max(len(a), len(b))
        if best is None or score < best[0]:
            best = (score, a + "\n" + b)
    return best[1]


def write(timeline: dict, build: Path) -> dict:
    cs = cues(timeline)
    srt = "\n".join(f"{i}\n{_ts(a)} --> {_ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(cs, 1))
    vtt = "WEBVTT\n\n" + "\n".join(f"{_ts(a, '.')} --> {_ts(b, '.')}\n{t}\n" for a, b, t in cs)
    (build / "captions.srt").write_text(srt, encoding="utf-8")
    (build / "captions.vtt").write_text(vtt, encoding="utf-8")
    return {"cues": len(cs)}


def wer(ref: list[str], hyp: list[str]) -> float:
    d = list(range(len(hyp) + 1))
    for i in range(1, len(ref) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(hyp) + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, prev + (ref[i - 1] != hyp[j - 1]))
            prev = cur
    return d[-1] / max(1, len(ref))


_NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine"}


_NUMWORDS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
                "eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion and point nought "
                "per cent percent".split())
_SPELL = [("metre", "meter"), ("litre", "liter"), ("colour", "color"), ("authoris", "authoriz"), ("tokenis", "tokeniz"),
          ("organis", "organiz"), ("recognis", "recogniz"), ("centre", "center"), ("programme", "program"), ("grey", "gray")]


def _tokens(text: str) -> list[str]:
    """Normalise for comparison only: numbers are written as words in the script and as digits by ASR, and
    ASR uses US spelling. Digits, number words and 'and' are dropped on both sides; spellings are unified."""
    out = []
    for w in text.replace("-", " ").split():
        n = norm(w)
        if not n or n.isdigit() or n in _NUMWORDS or any(ch.isdigit() for ch in n):
            continue
        for gb, us in _SPELL:
            n = n.replace(gb, us)
        out.append(n)
    return out


def verify(build: Path, audio: Path, model_size: str = "base.en") -> dict:
    """Transcribe the narration stem and compare with the script. Numbers and symbols are compared
    loosely (they are written differently by design), so the threshold is in policy, not zero."""
    from faster_whisper import WhisperModel

    tl = json.loads((build / "timeline.json").read_text())
    ref_words = [w["w"] for sc in tl["scenes"] for w in sc["words"]]
    import soundfile as sf
    from scipy.signal import resample_poly

    pcm, sr = sf.read(str(audio), dtype="float32")
    if pcm.ndim > 1:
        pcm = pcm.mean(axis=1)
    pcm = resample_poly(pcm, 16000, sr).astype("float32")  # decode ourselves: no PyAV dependency
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(pcm, language="en", beam_size=1, vad_filter=True)
    hyp_text = " ".join(s.text for s in segs)
    ref, hyp = _tokens(" ".join(ref_words)), _tokens(hyp_text)
    score = wer(ref, hyp)
    (build / "asr.txt").write_text(hyp_text, encoding="utf-8")
    return {"wer": round(score, 4), "ref_words": len(ref), "hyp_words": len(hyp), "model": model_size}
