"""Map TTS token timings back onto the script's display words and [[cue]] markers.

The narration a viewer reads (captions) is the *display* text. The TTS engine speaks a *spoken*
version (pronunciation respellings applied). We align by streaming normalised characters, which
survives tokens that split or merge words. Words the engine never timed are interpolated.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .spec import CUE_RE

_norm = re.compile(r"[^a-z0-9]")


def norm(s: str) -> str:
    return _norm.sub("", s.lower())


@dataclass
class Word:
    text: str          # display text (what captions show)
    spoken: str        # what the TTS engine was given
    start: float = -1.0
    end: float = -1.0


def split_display(narration: str, pron: dict[str, str]) -> tuple[list[Word], dict[str, int]]:
    """Return display words and, for each cue, the index of the word that follows it."""
    words: list[Word] = []
    cues: dict[str, int] = {}
    for part in re.split(r"(\[\[[a-z0-9_\-]+\]\])", narration):
        m = CUE_RE.fullmatch(part.strip()) if part.strip() else None
        if m:
            cues[m.group(1)] = len(words)
            continue
        for w in part.split():
            core = w.strip(".,;:!?\"'()—–")
            spoken = w.replace(core, pron[core]) if core and core in pron else w
            words.append(Word(w, spoken))
    return words, cues


def spoken_text(words: list[Word]) -> str:
    return " ".join(w.spoken for w in words)


def align(words: list[Word], tokens: list[tuple[str, float, float]]) -> list[Word]:
    """tokens: (text, start, end) in seconds. Fills Word.start/end in place."""
    # character stream of the spoken words, remembering which word owns each char
    owner: list[int] = []
    stream = []
    for i, w in enumerate(words):
        n = norm(w.spoken)
        stream.append(n)
        owner.extend([i] * len(n))
    s = "".join(stream)
    pos = 0
    for text, t0, t1 in tokens:
        n = norm(text)
        if not n or t0 is None or t1 is None:
            continue
        j = s.find(n, pos, pos + len(n) + 40)  # tolerate small gaps (numbers, symbols)
        if j < 0:
            continue
        span = owner[j : j + len(n)]
        for k in set(span):
            w = words[k]
            w.start = t0 if w.start < 0 else min(w.start, t0)
            w.end = max(w.end, t1)
        pos = j + len(n)
    align.coverage = sum(1 for w in words if w.start >= 0) / max(1, len(words))  # share timed directly, before interpolation
    _interpolate(words)
    return words


def _interpolate(words: list[Word]) -> None:
    n = len(words)
    known = [i for i, w in enumerate(words) if w.start >= 0]
    if not known:
        return
    for i, w in enumerate(words):
        if w.start >= 0:
            continue
        prev = max((k for k in known if k < i), default=None)
        nxt = min((k for k in known if k > i), default=None)
        if prev is None:
            w.start = w.end = words[nxt].start
        elif nxt is None:
            w.start = w.end = words[prev].end
        else:
            a, b = words[prev].end, words[nxt].start
            frac0 = (i - prev) / (nxt - prev)
            frac1 = (i - prev + 1) / (nxt - prev)
            w.start, w.end = a + (b - a) * frac0, a + (b - a) * min(frac1, 1)
    for i in range(1, n):  # monotonic
        if words[i].start < words[i - 1].start:
            words[i].start = words[i - 1].start
        if words[i].end < words[i].start:
            words[i].end = words[i].start


def proportional(words: list[Word], duration: float) -> list[Word]:
    """Fallback when the engine gives no timings: spread by character length."""
    total = sum(max(1, len(w.spoken)) for w in words) or 1
    t = 0.0
    for w in words:
        d = duration * max(1, len(w.spoken)) / total
        w.start, w.end = t, t + d
        t += d
    return words


def cue_times(words: list[Word], cues: dict[str, int], duration: float) -> dict[str, float]:
    out = {}
    for name, idx in cues.items():
        out[name] = words[idx].start if idx < len(words) else duration
    return out
