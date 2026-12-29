"""The desk queue (owner 2026-12-29: Shorts written on the owner's plan, posted by the daily run). No API calls."""
import json

import pytest

from trend import blocks, desk, run, write

BL = {"shape": "box", "x": 0, "y": .5, "z": 0, "sx": 1, "sy": 1, "sz": 1, "colour": "#aabbcc", "tilt": 0, "opacity": 1}


def _v(model, cam):
    return {"setting": "farm", "time": "day", "camera": cam, "effect": "none", "labels": [], "arrows": [], "number": {"value": "", "word": ""},
            "actors": [{"model": model, "colour": "", "size": "large", "at": "center", "action": "idle", "to": "", "word": ""}]}


def _short():
    said = ["Why does a cow need four stomach parts?", "A cow eats grass all day, often for eight hours or more in a field.",
            "Grass is tough to digest, because every blade has strong walls made of fibre.",
            "So the cow swallows it fast, then later brings it back up to chew it again slowly.",
            "Tiny microbes living in the first and biggest part break that fibre down into food.",
            "The next parts sort, squeeze and finally digest what the microbes have made for it.",
            "That is why a cow needs four stomach parts to live on grass."]
    roles = ["hook", "context", "explanation", "explanation", "evidence", "evidence", "revelation"]
    cams = ["push", "orbit", "close", "low", "top", "track_left", "pull"]
    beats = [{"role": r, "serves": "this beat explains part of the answer", "narration": n, "claims": ["T-001"], "red": [], "visual": _v("cow", c)}
             for r, n, c in zip(roles, said, cams)]
    beats[1]["visual"]["actors"][0]["model"] = "grass"
    plan = {"topic": "cow stomach", "question": "Why does a cow need four stomach parts?", "answer": "Microbes in its stomach break down tough grass fibre.",
            "title": "Why a cow has four stomach parts", "description": "d", "tags": ["cows"], "cover": {"lines": ["Four", "stomachs?"], "red": "Four", "year": ""},
            "sources": [{"id": "s1", "title": "t", "publisher": "p", "date": "2020", "url": "https://example.org", "kind": "official"}],
            "claims": [{"id": "T-001", "narration": "x", "sources": ["s1"], "support": "s", "limitations": ""}], "models": [], "beats": beats}
    return {"item": {"topic": "cow stomach", "why_trending": "a viral farm video"}, "plan": plan,
            "factcheck": {"claims": [{"id": "T-001", "verdict": "supported", "note": ""}]},
            "editorial": {"question": plan["question"], "answer": plan["answer"], "answer_sentence": said[-1], "notes": ""}}


@pytest.fixture(autouse=True)
def _look(monkeypatch):
    monkeypatch.setattr(write, "LOOK", "blocks")


def test_a_complete_short_has_no_problems():
    assert desk.problems(_short()) == []


def test_missing_verdicts_are_caught():
    d = _short()
    d["factcheck"]["claims"] = []
    d["editorial"]["answer_sentence"] = ""
    errs = " ".join(desk.problems(d))
    assert "verdict" in errs and "answer_sentence" in errs


def test_the_daily_run_builds_the_oldest_queued_short(tmp_path, monkeypatch):
    rec = tmp_path / "records" / "trends"
    (rec / "queue").mkdir(parents=True)
    (rec / "queue" / "20261229-a.json").write_text(json.dumps(_short()))
    (rec / "queue" / "20261230-b.json").write_text(json.dumps(_short()))
    monkeypatch.setattr(run, "REC", rec)
    monkeypatch.setattr(run, "QUEUE", rec / "queue")
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "save", lambda s: saved.update(s))
    monkeypatch.setattr(run.scan, "run", lambda *_a: {"youtube": [], "google_trends": []})
    saved: dict = {}
    run.from_queue({"ep_id": "T-20261229-a", "log": [], "skipped": []}, {}, run.now_utc())
    assert saved["route"] == "animate" and saved["editorial"]["ok"]
    assert (tmp_path / "episodes" / "T-20261229-a" / "short-1" / "episode.yml").exists()
    assert sorted(p.name for p in (rec / "queue").glob("*.json")) == ["20261230-b.json"]
    assert (rec / "queue" / "used" / "T-20261229-a-20261229-a.json").exists()
    assert (rec / "scan_latest.json").exists()


def test_an_empty_queue_posts_nothing_and_spends_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "REC", tmp_path)
    monkeypatch.setattr(run, "QUEUE", tmp_path / "queue")
    monkeypatch.setattr(run, "save", lambda s: saved.update(s))
    monkeypatch.setattr(run.scan, "run", lambda *_a: {})
    saved: dict = {}
    run.from_queue({"ep_id": "x", "route": "none", "log": [], "skipped": []}, {}, run.now_utc())
    assert saved["route"] == "none" and "empty" in saved["log"][-1]
