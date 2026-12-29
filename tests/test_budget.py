"""Cheaper Shorts (owner 2026-12-21): spending limits, model prices, the editorial gate's salvage. No API calls."""
import copy
from types import SimpleNamespace as NS

import pytest

from studio import align, voices
from trend import llm, run, write
from tests.test_editorial import GOOD, PASS


@pytest.fixture(autouse=True)
def _reset(monkeypatch):
    monkeypatch.setattr(llm, "_spent", {"usd": 0.0, "calls": 0, "searches": 0})
    monkeypatch.setattr(llm, "_mode", {})
    monkeypatch.setattr(llm, "CAP_USD", 1.5)


def _usage(i, o):
    return NS(input_tokens=i, output_tokens=o, cache_read_input_tokens=0, cache_creation_input_tokens=0, server_tool_use=None)


@pytest.mark.parametrize("model,i,o,usd", [
    ("claude-sonnet-5-5", 1_000_000, 100_000, 3.0), ("claude-haiku-5-5", 100_000, 10_000, 0.015),
    ("claude-haiku-5-5", 200_000, 10_000, 0.125), ("something-new", 1_000_000, 0, 4.0)])
def test_prices_per_model(model, i, o, usd):
    llm._account(_usage(i, o), model)
    assert llm._spent["usd"] == pytest.approx(usd)


def test_cap_blocks_the_next_call():
    llm._spent["usd"] = 1.5
    with pytest.raises(llm.BudgetExceeded):
        llm.ask("s", "p", {}, label="x")


def test_a_refused_option_only_loosens_its_own_kind_of_request(monkeypatch):
    import anthropic
    import httpx2
    seen = []

    class Stream:
        def __init__(self, kw):
            self.kw = kw

        def __enter__(self):
            if self.kw.get("tools") and "format" in self.kw["output_config"]:
                req = httpx2.Request("POST", "https://x")
                raise anthropic.BadRequestError("no", response=httpx2.Response(400, request=req), body=None)
            seen.append((self.kw["model"], "format" in self.kw["output_config"]))
            return self

        def __exit__(self, *_a):
            return False

        def get_final_message(self):
            return NS(usage=_usage(1, 1), stop_reason="end_turn", content=[NS(type="text", text='{"a": 1}')])

    api = NS(stream=lambda **kw: Stream(kw))
    monkeypatch.setattr(llm, "_client", NS(messages=api, beta=NS(messages=api)))
    assert llm.ask("s", "p", {}, search=1, fetch=1, label="script") == {"a": 1}
    assert llm.ask("s", "p", {}, label="editorial review") == {"a": 1}
    assert llm.ask("s", "p", {}, label="pick", model=llm.SMALL) == {"a": 1}
    assert seen == [("claude-sonnet-5-5", False), ("claude-sonnet-5-5", True), ("claude-haiku-5-5", True)]


def test_cutaways_are_off_and_refused():
    p = copy.deepcopy(GOOD)
    p.update(title="t", claims=[], sources=[])
    p["beats"][2]["visual"] = {"type": "MECHANISM", "photo_id": "p1", "mechanism": {}}
    assert any("not available" in e for e in write.lint(p, {"p1"}))
    assert "BUDGET RULE" in write.style()


def _gate(monkeypatch, reviews, lint=lambda *_a: []):
    it, edits = iter(reviews), []
    monkeypatch.setattr(write, "editorial_review", lambda *_a: copy.deepcopy(next(it)))
    monkeypatch.setattr(write, "edit_for_editorial", lambda p, *_a: edits.append(1) or copy.deepcopy(p))
    monkeypatch.setattr(write, "lint", lint)
    p = copy.deepcopy(GOOD)
    p["claims"] = []
    log = []
    plan, ed = run.editorial_gate(p, [], set(), log, fix=True)
    return plan, ed, len(edits), log


def _flag(*beats):
    return {**PASS, "ok": False, "beats": [{"beat": b, "serves_question": True, "off_topic_or_decorative": False,
                                            "needs_inference": False, "picture_demonstrates": False} for b in beats]}


def test_gate_edits_three_times_then_passes(monkeypatch):
    _, ed, edits, _ = _gate(monkeypatch, [_flag(3), _flag(3), _flag(3), PASS])
    assert ed["ok"] and edits == 3


def test_gate_cuts_a_beat_that_stays_bad_and_reviews_again(monkeypatch):
    plan, ed, _, log = _gate(monkeypatch, [_flag(3)] * 4 + [PASS])
    assert ed["ok"] and len(plan["beats"]) == 4 and "passed" in log[-1]


@pytest.mark.parametrize("beat", [1, 5])
def test_gate_never_cuts_the_hook_or_the_answer(monkeypatch, beat):
    _, ed, _, _ = _gate(monkeypatch, [_flag(beat)] * 4)
    assert ed is None


def test_gate_still_rejects_when_the_cut_script_fails(monkeypatch):
    _, ed, _, _ = _gate(monkeypatch, [_flag(3)] * 5)
    assert ed is None


def _coverage(sentence, heard):
    words, _ = align.split_display(sentence, {})
    toks = [(w, i * 0.3, i * 0.3 + 0.25) for i, w in enumerate(heard.split())]
    align.align(words, voices._relabel(sentence, toks))
    return align.align.coverage


def test_words_heard_with_another_spelling_keep_their_real_time():
    s = "Their larvae sewed 10 leaves together."
    assert _coverage(s, "Their larvi sowed ten leaves together.") == 1.0


def test_words_that_were_never_heard_still_fail_the_timing_gate():
    assert _coverage("Their larvae sewed ten big green leaves together.", "Their larvae sewed leaves together.") < 0.85
