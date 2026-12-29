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


def _capture(monkeypatch, answer=None):
    sent = []

    def fake(system, prompt, *_a, **k):
        sent.append((system, prompt, k))
        return copy.deepcopy(answer or PASS)
    monkeypatch.setattr(write.llm, "ask", fake)
    return sent


def _plan():
    p = copy.deepcopy(GOOD)
    p.update(title="Why school buses are yellow", claims=[], sources=[])
    return p


def test_second_review_knows_its_earlier_requests_and_what_changed(monkeypatch):
    sent = _capture(monkeypatch)
    old, new = _plan(), _plan()
    new["beats"][2]["narration"] = "One standard cut costs, because every maker could build the same bus."
    write.editorial_review(old, [])
    write.editorial_review(new, [], old, "Beat 3: say why one standard cuts costs")
    assert write.SECOND_LOOK not in sent[0][0] and "previous_problems" not in write.json.loads(sent[0][1])
    body = write.json.loads(sent[1][1])
    assert write.SECOND_LOOK in sent[1][0] and "cuts costs" in body["previous_problems"]
    assert [b["changed"] for b in body["beats"]] == [False, False, True, False, False]


def test_second_review_still_rejects(monkeypatch):
    _capture(monkeypatch, {**PASS, "missing_links": ["never says why"]})
    assert write.editorial_review(_plan(), [], _plan(), "x")["ok"] is False


def test_editorial_fix_may_look_up_a_missing_reason(monkeypatch):
    sent = _capture(monkeypatch, _plan())
    write.edit_for_editorial(_plan(), "Beat 3: say why", [])
    assert sent[0][2]["search"] > 0 and write.ACCURACY in sent[0][0]


def _gate(monkeypatch, reviews, fix=True, approved=None):
    from trend import run
    seen, edits = [], []

    def review(plan, _lib, before=None, problems=""):
        seen.append((before, problems))
        return copy.deepcopy(reviews[len(seen) - 1])

    def edit(plan, problems, _lib, _lookup=True):
        edits.append(problems)
        return copy.deepcopy(plan)
    monkeypatch.setattr(run.write, "editorial_review", review)
    monkeypatch.setattr(run.write, "edit_for_editorial", edit)
    monkeypatch.setattr(run.write, "lint", lambda *_a: [])
    out = run.editorial_gate(_plan(), [], set(), [], fix, approved)
    return out[1], seen, edits


NO = {**PASS, "ok": False, "answered": False}


def test_gate_hands_the_request_to_the_next_review(monkeypatch):
    ed, seen, edits = _gate(monkeypatch, [NO, PASS])
    assert ed and len(edits) == 1 and seen[0] == (None, "") and seen[1][0] and seen[1][1] == edits[0]


def test_gate_still_rejects_after_the_last_edit(monkeypatch):
    ed, seen, edits = _gate(monkeypatch, [NO] * 4)
    assert ed is None and len(seen) == 4 and len(edits) == 3


def test_unavailable_review_is_not_sent_to_the_writer_and_never_passes(monkeypatch):
    gone = {"ok": False, "unavailable": True, "problems": ["editorial review unavailable"], "beats": []}
    ed, _seen, edits = _gate(monkeypatch, [gone, PASS])
    assert ed and edits == []
    ed, _seen, edits = _gate(monkeypatch, [gone] * 4)
    assert ed is None and edits == []


def test_every_review_is_told_where_the_chain_of_reasons_stops(monkeypatch):
    sent = _capture(monkeypatch)
    write.editorial_review(_plan(), [])
    write.editorial_review(_plan(), [], _plan(), "x")
    assert all(write.WHERE_WHY_STOPS in s[0] and write.EDITORIAL_REVIEW in s[0] for s in sent)


def test_edit_without_lookup_has_no_web_and_may_not_add_facts(monkeypatch):
    sent = _capture(monkeypatch, _plan())
    write.edit_for_editorial(_plan(), "Beat 3: say why", [], lookup=False)
    system, _, k = sent[0]
    assert k["search"] == 0 and k["fetch"] == 0 and write.NO_LOOKUP in system and write.ACCURACY not in system


def test_only_the_first_edit_looks_things_up_and_only_for_a_reason(monkeypatch):
    from trend import run
    picture = {**PASS, "ok": False, "beats": [{"beat": 1, "serves_question": True, "picture_demonstrates": False}]}
    for first, want in ((NO, [True, False, False]), (picture, [False, False, False])):
        got = []
        monkeypatch.setattr(run.write, "editorial_review", lambda *_a, f=first: copy.deepcopy(f))
        monkeypatch.setattr(run.write, "edit_for_editorial", lambda p, _f, _l, lookup, g=got: g.append(lookup) or copy.deepcopy(p))
        monkeypatch.setattr(run.write, "lint", lambda *_a: [])
        assert run.editorial_gate(_plan(), [], set(), [], True)[1] is None and got == want


def test_later_fixes_are_compared_with_the_approved_version(monkeypatch):
    old = _plan()
    ed, seen, _ = _gate(monkeypatch, [PASS], fix=False, approved=old)
    assert ed and seen[0][0] is old


def test_a_new_question_puts_every_beat_back_under_review(monkeypatch):
    sent = _capture(monkeypatch)
    write.editorial_review({**_plan(), "question": "Why did 1939 matter for buses?"}, [], _plan(), "x")
    assert all(b["changed"] for b in write.json.loads(sent[0][1])["beats"])
