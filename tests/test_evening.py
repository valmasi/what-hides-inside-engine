"""Desk Shorts must never get in the way of the daily investigations (owner 2026-12-30). No network."""
import datetime as dt
from pathlib import Path

import pytest

from trend import evening

UTC = dt.timezone.utc
WINTER = dt.datetime(2026, 12, 30, 20, 7, tzinfo=UTC)
DESK = {"published": "2026-12-30T20:10:00Z", "description": "x\n\n[studio:T-20261230-a]"}


def test_goes_out_after_the_investigation():
    for state in (None, "scheduled", "public"):
        assert evening.why_not(WINTER, state, [], 1) == ""


@pytest.mark.parametrize("hour", [0, 7, 9, 12, 14, 18, 19, 23])
def test_never_outside_the_evening_window(hour):
    assert "London" in evening.why_not(WINTER.replace(hour=hour), None, [], 1)


def test_summer_time_is_followed():
    assert evening.why_not(dt.datetime(2027, 7, 1, 19, 7, tzinfo=UTC), None, [], 1) == ""       # 20:07 London
    assert "London" in evening.why_not(dt.datetime(2027, 7, 1, 18, 7, tzinfo=UTC), None, [], 1)  # 19:07 London
    assert "London" in evening.why_not(dt.datetime(2027, 7, 1, 22, 7, tzinfo=UTC), None, [], 1)  # 23:07 London


def test_holds_while_an_investigation_upload_is_unfinished():
    for state in ("reserved", "private", "None"):
        assert "investigation" in evening.why_not(WINTER, state, [], 1)


def test_one_desk_short_a_day():
    assert "already" in evening.why_not(WINTER, None, [DESK], 1)
    assert evening.why_not(WINTER, None, [{**DESK, "published": "2026-12-29T20:10:00Z"}], 1) == ""
    assert evening.why_not(WINTER, None, [{**DESK, "description": "an investigation"}], 1) == ""


def test_empty_queue():
    assert "empty" in evening.why_not(WINTER, None, [], 0)


def test_the_workflow_keeps_to_itself():
    y = (Path(__file__).parent.parent / ".github/workflows/desk-short.yml").read_text(encoding="utf-8")
    assert "group: desk-short" in y and "group: daily-trend" not in y
    assert "dispatch" not in y.replace("workflow_dispatch", "") and "investigations" not in y.split("jobs:")[1]
    assert y.count("python -m trend.evening") == 2
