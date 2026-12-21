"""Owner's editorial rules (2026-12-20): the code-checkable parts, without any API call."""
import copy

import pytest

from trend import write


def _beat(role, narration, serves="this beat explains why the answer is true", colour=False, vtype="REAL_PHOTO"):
    return {"role": role, "serves": serves, "narration": narration, "claims": [], "year": "", "tag": "", "label": "",
            "red": [], "illustrative": False, "full_colour": colour,
            "visual": {"type": vtype, "photo_id": "p1", "mechanism": {}}}


GOOD = {
    "question": "Why are school buses yellow?",
    "answer": "A 1939 conference picked one shade so buses would be easy to spot and cheap to make.",
    "beats": [
        _beat("hook", "Why is almost every school bus the same yellow?", colour=True),
        _beat("context", "Before 1939, buses came in many colours and makes.", colour=True),
        _beat("explanation", "A national conference wanted one standard to cut costs."),
        _beat("evidence", "Its report fixed the shade, still used in the standard today."),
        _beat("revelation", "That is why every school bus is the same yellow.", colour=True),
    ],
}


def test_good_plan_passes_editorial_lint():
    assert write.editorial_lint(GOOD) == []


def test_missing_question_and_answer_fail():
    p = {**GOOD, "question": "", "answer": "Yes."}
    errs = " ".join(write.editorial_lint(p))
    assert "'question'" in errs and "'answer'" in errs


def test_arc_must_end_on_the_revelation_and_include_every_role():
    p = copy.deepcopy(GOOD)
    p["beats"] = [p["beats"][0], p["beats"][2], p["beats"][4], p["beats"][3]]  # no context, revelation not last
    errs = " ".join(write.editorial_lint(p))
    assert "revelation" in errs and "'context'" in errs


def test_roles_out_of_order_fail():
    p = copy.deepcopy(GOOD)
    p["beats"][1], p["beats"][2] = p["beats"][2], p["beats"][1]  # explanation before context
    assert any("out of order" in e for e in write.editorial_lint(p))


def test_beat_without_a_reason_to_exist_fails():
    p = copy.deepcopy(GOOD)
    p["beats"][2]["serves"] = ""
    assert any("beat 3" in e and "serves" in e for e in write.editorial_lint(p))


@pytest.mark.parametrize("text,expected", [
    ("Why is almost every school bus the same yellow?", False),  # a single colour word alone is not about colour
    ("The dye turned the cloth purple.", True),
    ("Red and green lights meant stop and go.", True),
    ("The engine pushes the piston down.", False),
])
def test_colour_detection(text, expected):
    assert write.colour_beat(text) is expected


def test_colour_beats_must_be_shown_in_colour_and_auto_colour_fixes_it():
    p = copy.deepcopy(GOOD)
    p["beats"][1]["full_colour"] = False
    assert any("beat 2" in e and "colour" in e for e in write.editorial_lint(p))
    write.auto_colour(p)
    assert write.editorial_lint(p) == []


def test_editor_colour_verdict_switches_beats_to_colour():
    p = copy.deepcopy(GOOD)
    review = {"beats": [{"beat": 3, "colour_needed": True}, {"beat": 9, "colour_needed": True}]}
    assert write.apply_colour(p, review) == [3]
    assert p["beats"][2]["full_colour"] is True


def test_editorial_review_never_trusts_the_models_own_ok(monkeypatch):
    def fake(*_a, **_k):
        return {"question_clear": True, "answered": True, "answer_sentence": "x", "ok": True, "problems": [],
                "missing_links": ["says buses were many colours, then one yellow, never says who decided"],
                "unexplained_facts": [], "beats": []}
    monkeypatch.setattr(write.llm, "ask", fake)
    p = copy.deepcopy(GOOD)
    p.update(title="Why school buses are yellow", claims=[])
    r = write.editorial_review(p, [{"id": "p1", "caption": "a yellow school bus"}])
    assert r["ok"] is False
    assert "Missing logical link" in write.editorial_feedback(r)


def _review_with(monkeypatch, *answers):
    """Run editorial_review with scripted llm.ask answers (exceptions are raised); returns (review, number of calls)."""
    calls = []

    def fake(*_a, **_k):
        a = answers[len(calls)]
        calls.append(1)
        if isinstance(a, Exception):
            raise a
        return copy.deepcopy(a)
    monkeypatch.setattr(write.llm, "ask", fake)
    p = copy.deepcopy(GOOD)
    p.update(title="Why school buses are yellow", claims=[])
    return write.editorial_review(p, [{"id": "p1", "caption": "a yellow school bus"}]), len(calls)


PASS = {"question_clear": True, "answered": True, "answer_sentence": "x", "ok": True, "problems": [],
        "missing_links": [], "unexplained_facts": [], "beats": []}


def test_unreadable_review_is_asked_again(monkeypatch):
    r, n = _review_with(monkeypatch, ValueError("no JSON"), PASS)
    assert r["ok"] is True and n == 2


def test_two_unreadable_reviews_still_block(monkeypatch):
    r, n = _review_with(monkeypatch, ValueError("no JSON"), ValueError("no JSON"))
    assert r["ok"] is False and n == 2 and "unavailable" in r["problems"][0]


def test_a_real_rejection_is_not_asked_again(monkeypatch):
    r, n = _review_with(monkeypatch, {**PASS, "answered": False}, PASS)
    assert r["ok"] is False and n == 1


def test_spending_cap_still_stops_the_retry(monkeypatch):
    with pytest.raises(write.llm.BudgetExceeded):
        _review_with(monkeypatch, ValueError("no JSON"), write.llm.BudgetExceeded("cap"))


def test_mechanism_is_no_longer_forced():
    """Rule 6: an unrelated cutaway is removed, so a Short with no MECHANISM beat must not fail the lint for it."""
    p = copy.deepcopy(GOOD)
    p.update(title="Why school buses are yellow", claims=[], sources=[])
    errs = write.lint(p, {"p1"})
    assert not any("MECHANISM" in e for e in errs)
