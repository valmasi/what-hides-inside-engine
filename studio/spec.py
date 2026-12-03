"""Versioned data contracts for the studio (scene spec v1, evidence ledger, jobs).

Every episode lives in episodes/<id>/ and is described by episode.yml (validated by Episode)
plus evidence.yml (validated by EvidenceLedger). Generated JSON Schemas are written to schemas/.
"""
from __future__ import annotations

import re
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

SPEC_VERSION = "1.0"
CUE_RE = re.compile(r"\[\[([a-z0-9_\-]+)\]\]")


class Renderer(str, Enum):
    remotion = "remotion"
    hyperframes = "hyperframes"
    manim = "manim"
    blender = "blender"
    ffmpeg = "ffmpeg"


class Scene(BaseModel):
    """One narrated scene. Duration comes from the narration unless `min_seconds` is larger."""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9\-]*$")
    component: str                                    # Remotion component name
    narration: str = ""                               # may contain [[cue]] markers
    purpose: str = ""
    camera: str = ""                                  # camera / movement note for the storyboard
    claims: list[str] = []                            # claim ids from evidence.yml
    renderer: Renderer = Renderer.remotion
    pad_before: float = 0.25
    pad_after: float = 0.85
    min_seconds: float = 0.0
    illustrative: bool = False                        # shows a simplification -> on-screen label required
    props: dict = {}
    est_cost_gbp: float = 0.0

    @property
    def cues(self) -> list[str]:
        return CUE_RE.findall(self.narration)

    @property
    def spoken_text(self) -> str:
        return re.sub(r"\s+", " ", CUE_RE.sub("", self.narration)).strip()


class Episode(BaseModel):
    spec_version: Literal["1.0"] = "1.0"
    id: str = Field(pattern=r"^[A-Z]-[a-z0-9\-]+$")
    pilot: Literal["A", "B", "C"]
    kind: Literal["long", "short"]
    title_working: str
    composition: str                                  # Remotion composition id
    width: int = 1920
    height: int = 1080
    fps: int = 30
    voice: Optional[str] = None
    voice_engine: Optional[dict] = None              # overrides config voice block (engine, design, ...)
    speed: float = 1.0
    music: dict = {"mood": "curious", "seed": 1, "level_db": -24}
    pronunciations: dict[str, str] = {}               # display word -> spoken respelling
    scenes: list[Scene]

    @model_validator(mode="after")
    def _unique(self):
        ids = [s.id for s in self.scenes]
        if len(ids) != len(set(ids)):
            raise ValueError("scene ids must be unique")
        if self.kind == "short" and (self.width, self.height) != (1080, 1920):
            raise ValueError("shorts must be 1080x1920")
        return self

    @property
    def words(self) -> int:
        return sum(len(s.spoken_text.split()) for s in self.scenes)


class Verdict(str, Enum):
    supported = "supported"
    qualified = "qualified"          # true with the stated qualification in narration
    illustrative = "illustrative"    # simplification, labelled on screen
    unsupported = "unsupported"      # must not appear in narration
    pending = "pending"


class Source(BaseModel):
    id: str
    title: str
    publisher: str
    date: str = ""
    url: str
    kind: Literal["standard", "official", "regulator", "scheme", "paper", "review", "manufacturer", "reference", "other"]
    accessed: str
    licence_note: str = "cited only; no figures reproduced"


class Claim(BaseModel):
    id: str = Field(pattern=r"^[A-C]-\d{3}$")
    narration: str                   # exact wording (or the sentence it appears in)
    sources: list[str]               # Source ids
    support: str                     # paraphrase of the supporting passage
    limitations: str = ""
    kind: Literal["evidence", "inference", "hypothesis", "illustration"] = "evidence"
    confidence: Literal["high", "medium", "low"] = "high"
    verdict: Verdict = Verdict.pending
    reviewer: str = ""               # separate review pass (role: fact-verification)

    @field_validator("sources")
    @classmethod
    def _has_source(cls, v, info):
        return v


class EvidenceLedger(BaseModel):
    pilot: Literal["A", "B", "C"]
    sources: list[Source]
    claims: list[Claim]

    @model_validator(mode="after")
    def _refs(self):
        known = {s.id for s in self.sources}
        for c in self.claims:
            if c.verdict != Verdict.illustrative and c.kind != "illustration" and not c.sources:
                raise ValueError(f"{c.id} has no source")
            missing = [s for s in c.sources if s not in known]
            if missing:
                raise ValueError(f"{c.id} cites unknown sources {missing}")
        return self


class JobState(str, Enum):
    BACKLOG = "BACKLOG"
    RESEARCH = "RESEARCH"
    VERIFIED = "VERIFIED"
    SCRIPT = "SCRIPT"
    STORYBOARD = "STORYBOARD"
    RENDER = "RENDER"
    QA = "QA"
    APPROVAL = "APPROVAL"
    PRIVATE_UPLOADED = "PRIVATE_UPLOADED"
    RELEASED = "RELEASED"
    ANALYTICS = "ANALYTICS"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
