"""Blocky 3D look (owner 2026-12-21): scene lists only name things the renderer can draw. No API calls."""
import copy
import re
from pathlib import Path

import pytest

from trend import blocks, write

SRC = Path(__file__).resolve().parents[1] / "animation" / "src" / "scenes" / "blocks"


def _v(**x):
    v = {"setting": "meadow", "time": "day", "camera": "push", "effect": "none", "labels": [], "arrows": [], "number": {"value": "", "word": ""},
         "actors": [{"model": "cow", "colour": "", "size": "large", "at": "center", "action": "idle", "to": "", "word": ""}]}
    return {**v, **x}


def _plan(*visuals):
    say = "Why does the brown cow eat 40 kilos of grass?"
    return blocks.fill({"models": [], "beats": [{"role": "hook", "serves": "asks the main question", "narration": say, "claims": [], "red": [], "visual": v} for v in visuals]})


@pytest.fixture(autouse=True)
def _look(monkeypatch):
    monkeypatch.setattr(write, "LOOK", "blocks")


def test_a_good_scene_passes():
    assert blocks.lint(_plan(_v())) == []


@pytest.mark.parametrize("change,problem", [
    ({"actors": [{**_v()["actors"][0], "model": "unicorn"}]}, "not in the set"),
    ({"actors": [{**_v()["actors"][0], "word": "banana"}]}, "not one word spoken"),
    ({"actors": [{**_v()["actors"][0], "action": "drop"}]}, "first frame"),
    ({"actors": [_v()["actors"][0]] * 2}, "same place"),
    ({"number": {"value": "90 kilos", "word": "40"}}, "not spoken"),
    ({"labels": [{"actor": 3, "text": "Cow", "word": "cow"}]}, "valid actor"),
    ({"arrows": [{"from": 0, "to": 0, "word": "cow"}]}, "two different actors"),
])
def test_bad_scenes_are_caught(change, problem):
    assert any(problem in e for e in blocks.lint(_plan(_v(**change))))


def test_repeated_scene_is_caught():
    assert any("repeats" in e for e in blocks.lint(_plan(_v(), _v())))


def test_own_model_is_checked_and_travels_with_its_scene():
    bl = {"shape": "box", "x": 0, "y": .5, "z": 0, "sx": 1, "sy": 1, "sz": 1, "colour": "#aabbcc", "tilt": 0, "opacity": 1}
    p = _plan(_v(actors=[{**_v()["actors"][0], "model": "loom"}]))
    p["models"] = [{"name": "loom", "blocks": [bl] * 5}]
    assert blocks.lint(p) == []
    assert blocks.visuals_from(p)[0]["models"][0]["name"] == "loom"
    p["models"][0]["blocks"] = [{**bl, "colour": "red"}] * 5
    assert any("#rrggbb" in e for e in blocks.lint(p))


def test_every_name_the_writer_may_use_exists_in_the_renderer():
    src = "".join((SRC / f).read_text(encoding="utf-8") for f in ("props.ts", "creatures.ts", "models.tsx", "Blocks3D.tsx"))
    for n in blocks.ALL | set(blocks.PLACES) | set(blocks.SLOTS) | set(blocks.SIZES):
        assert re.search(rf"\b{n}: (\{{|q\(|b\(|\[|[\d.])", src) or f'"{n}"' in src, n
    for n in blocks.CAMERAS[1:] + blocks.EFFECTS[1:]:
        assert f'case "{n}"' in src or re.search(rf"\b{n}: \{{ n:", src), n
    for n in set(blocks.ACTIONS) - {"idle"}:
        assert f'"{n}"' in src, n


def test_prompts_and_schema_switch_to_3d():
    s = write.style()
    assert "blocky 3D" in s and "ONE CENTRAL QUESTION" in s and "VERIFIED free photos" not in s
    sc = write.plan_schema()
    assert "models" in sc["required"] and "photo_id" not in str(sc)
    assert "photo_id" in str(write.PLAN_SCHEMA)


def test_edits_send_the_writer_only_its_own_fields():
    p = _plan(_v())
    b = blocks.bare(copy.deepcopy(p))["beats"][0]
    assert "year" not in b and "full_colour" not in b and b["visual"]["setting"] == "meadow"


def test_scene_in_words():
    v = _v(labels=[{"actor": 0, "text": "Cow", "word": "cow"}], number={"value": "40 kilos", "word": "40"})
    t = blocks.describe(v)
    assert "large cow at center: idle" in t and "40 kilos" in t
