"""Runs that died for the wrong reason (25-26 Dec 2026): broken JSON, lost spend, cut explanations. No API calls."""
import copy
import json
from types import SimpleNamespace as NS

import pytest
import yaml

from tests.test_blocks import _v
from trend import blocks, llm, run, write

SCHEMA = {"type": "object", "required": ["a", "n", "word"], "properties": {
    "a": {"type": "string", "enum": ["one two", "three"]}, "n": {"type": "integer"}, "word": {"type": "string"}}}
OK = '{"a": "one two", "n": 3, "word": "x"}'
BROKEN = '{"a": "one two" "n": 3, "word": "x"}'


@pytest.fixture
def api(monkeypatch):
    """Scripted answers, in order; returns the models that were asked."""
    monkeypatch.setattr(llm, "_spent", {"usd": 0.0, "calls": 0, "searches": 0})
    monkeypatch.setattr(llm, "_mode", {})
    monkeypatch.setattr(llm, "CAP_USD", 1.0)

    def setup(*answers):
        asked, it = [], iter(answers)

        class Stream:
            def __init__(self, **kw):
                asked.append(kw["model"])

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def get_final_message(self):
                u = NS(input_tokens=1000, output_tokens=1000, cache_read_input_tokens=0, cache_creation_input_tokens=0, server_tool_use=None)
                return NS(usage=u, stop_reason="end_turn", content=[NS(type="text", text=next(it))])
        m = NS(stream=lambda **kw: Stream(**kw))
        monkeypatch.setattr(llm, "_client", NS(messages=m, beta=NS(messages=m)))
        return asked
    return setup


def test_a_missing_comma_is_mended_by_the_small_model(api):
    asked = api(BROKEN, OK)
    assert llm.ask("s", "p", SCHEMA, label="editorial fix") == json.loads(OK)
    assert asked == [llm.MODEL, llm.SMALL] and llm._spent["calls"] == 2


@pytest.mark.parametrize("bad_mend", [OK.replace("one two", "three"), OK.replace('"n": 3', '"n": 30'), "sorry"])
def test_a_mend_that_changes_the_content_is_refused_and_asked_again(api, bad_mend):
    asked = api(BROKEN, bad_mend, OK)
    assert llm.ask("s", "p", SCHEMA) == json.loads(OK)
    assert asked == [llm.MODEL, llm.SMALL, llm.MODEL]


def test_the_schema_is_checked_here_and_empty_fields_are_filled(api):
    api('{"a": "four", "n": 3, "word": ""}', '{"a": "three", "n": 3}')
    assert llm.ask("s", "p", SCHEMA) == {"a": "three", "n": 3, "word": ""}


def test_two_unusable_answers_stop(api):
    asked = api("no", "no", OK)
    with pytest.raises(llm.BadAnswer):
        llm.ask("s", "p", SCHEMA)
    assert len(asked) == 2


def test_the_cap_also_stops_the_second_ask(api, monkeypatch):
    api("no", OK)
    monkeypatch.setattr(llm, "CAP_USD", 0.001)
    with pytest.raises(llm.BudgetExceeded):
        llm.ask("s", "p", SCHEMA)


def _plan(n=6, **visual):
    say = ["Why does the brown cow eat 40 kilos of grass?"] + [f"The cow eats grass because of reason {k}." for k in range(1, n)]
    cams = blocks.CAMERAS
    beats = [{"role": "hook", "serves": "asks the main question", "narration": s, "claims": [], "red": [],
              "visual": copy.deepcopy(_v(camera=cams[k], **visual))} for k, s in enumerate(say)]
    return blocks.fill({"models": [], "title": "t", "beats": beats})


def test_tidy_removes_what_is_not_spoken_and_keeps_the_rest():
    p = _plan(1, labels=[{"actor": 0, "text": "6 to 8", "word": "cow"}, {"actor": 0, "text": "Cow", "word": "banana"}],
              number={"value": "40 kilos", "word": "40"})
    assert blocks.lint(p)
    v = blocks.tidy(p)["beats"][0]["visual"]
    assert blocks.lint(p) == [] and v["labels"] == [{"actor": 0, "text": "Cow", "word": ""}] and v["number"]["value"] == "40 kilos"


def test_only_the_fact_check_fix_may_look_up_sources(monkeypatch):
    sent = []
    monkeypatch.setattr(write, "LOOK", "blocks")
    monkeypatch.setattr(write.llm, "ask", lambda system, _p, _s, **k: sent.append((system, k)) or _plan())
    write.revise(_plan(), "x", [])
    write.revise(_plan(), "x", [], sources=True)
    assert sent[0][1]["search"] == 0 and "facts, claims or sources" not in sent[1][0]
    assert sent[1][1]["search"] == 2 and write.ACCURACY in sent[1][0] and write.ACCURACY not in sent[0][0]


@pytest.fixture
def episode(tmp_path, monkeypatch):
    def setup(n=6, spend=0.9):
        plan = _plan(n)
        monkeypatch.setattr(run, "ROOT", tmp_path)
        monkeypatch.setattr(run, "B", tmp_path / "b")
        monkeypatch.setattr(run, "STATE", tmp_path / "b" / "state.json")
        monkeypatch.setattr(run, "REC", tmp_path / "rec")
        monkeypatch.setattr(run, "load_policy", lambda: {"trend": {"day_cap_usd": 2.0}})
        monkeypatch.setattr(write, "LOOK", "blocks")
        monkeypatch.setattr(llm, "_spent", {"usd": 0.0, "calls": 0, "searches": 0})
        monkeypatch.setattr(llm, "CAP_USD", 2.0)
        (tmp_path / "ep" / "short-1").mkdir(parents=True)
        (tmp_path / "b").mkdir()
        (tmp_path / "b" / "plan.json").write_text(json.dumps(plan))
        scenes = [{"id": f"b{k}", "narration": b["narration"], "props": {"visual": v}}
                  for k, (b, v) in enumerate(zip(plan["beats"], blocks.visuals_from(plan)))]
        f = tmp_path / "ep" / "short-1" / "episode.yml"
        f.write_text(yaml.safe_dump({"scenes": scenes}))
        run.save({"folder": "ep", "route": "animate", "drop_scenes": [5], "log": [], "skipped": [], "item": {"topic": "cows"},
                  "spend": {"usd": spend, "calls": 1, "searches": 0}, "visual_review": {"problems": ["Scene 5: child hidden"]}})
        return lambda: yaml.safe_load(f.read_text())["scenes"]
    return setup


def _answer(monkeypatch, scene=5, **v):
    monkeypatch.setattr(write.llm, "ask", lambda *_a, **_k: {"scenes": [{"scene": scene, "visual": _v(setting="farm", camera="low", **v)}]})


def test_a_failed_scene_is_redrawn_with_its_words_untouched(episode, monkeypatch):
    scenes = episode()
    before = scenes()
    _answer(monkeypatch)
    run.cmd_dropscenes(None)
    after = scenes()
    assert [s["narration"] for s in after] == [s["narration"] for s in before]
    assert after[4]["props"]["visual"]["setting"] == "farm" and after[3] == before[3] and run.load()["repaired"]


@pytest.mark.parametrize("why", ["wrong scene", "bad scene", "no money"])
def test_scenes_that_cannot_be_redrawn_are_cut_as_before(episode, monkeypatch, why):
    scenes = episode(spend=2.25 if why == "no money" else 0.9)
    _answer(monkeypatch, scene=2 if why == "wrong scene" else 5, **({"actors": []} if why == "bad scene" else {}))
    run.cmd_dropscenes(None)
    assert len(scenes()) == 5 and run.load()["route"] == "animate"


def test_a_short_that_can_be_neither_redrawn_nor_cut_is_not_posted(episode, monkeypatch):
    episode(n=5, spend=2.25)
    run.cmd_dropscenes(None)
    assert run.load()["route"] == "failed" and run.load()["skipped"]


def _plan_run(tmp_path, monkeypatch, writer):
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "B", tmp_path / "b")
    monkeypatch.setattr(run, "STATE", tmp_path / "b" / "state.json")
    monkeypatch.setattr(run, "REC", tmp_path / "rec")
    monkeypatch.setattr(run, "load_policy", lambda: {"switches": {"trend_daily": True}, "trend": {"style": "blocks"}})
    monkeypatch.setattr(run, "require_not_paused", lambda _p: None)
    monkeypatch.setattr(run.scan, "run", lambda *_a: {})
    monkeypatch.setattr(run.pick, "choose", lambda *_a: [{"topic": "one"}, {"topic": "two"}])
    monkeypatch.setattr(run.pick, "public_domain_source", lambda *_a: None)
    monkeypatch.setattr(llm, "_spent", {"usd": 0.0, "calls": 0, "searches": 0})
    monkeypatch.setattr(llm, "CAP_USD", 2.0)
    monkeypatch.setattr(write, "LOOK", "photos")
    monkeypatch.setattr(write, "write", writer)
    for k in ("ANTHROPIC_API_KEY", "YT_REFRESH_TOKEN", "YT_CLIENT_ID"):
        monkeypatch.setenv(k, "x")
    run.cmd_plan(NS(force=True))


def test_an_unreadable_answer_moves_on_to_the_next_topic(tmp_path, monkeypatch):
    seen = []

    def writer(item, *_a):
        seen.append(item["topic"])
        raise llm.BadAnswer("no JSON")
    _plan_run(tmp_path, monkeypatch, writer)
    assert seen == ["one", "two"] and len(run.load()["skipped"]) == 2


def test_a_crash_keeps_its_spend_on_the_books(tmp_path, monkeypatch):
    def writer(*_a):
        llm._spent.update(usd=0.5, calls=3)
        raise KeyError("boom")
    with pytest.raises(KeyError):
        _plan_run(tmp_path, monkeypatch, writer)
    assert run.load()["spend"]["usd"] == 0.5 and "boom" in run.load()["skipped"][0]["why"]
