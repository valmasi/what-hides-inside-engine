"""When may a desk Short go out? (owner 2026-12-30: "Yes, add it": desk Shorts at 20:00 London, without getting in the way of
the daily investigations, which go out at 19:00 London and refuse to publish when anything else is on the channel that day.)

    python -m trend.evening           # prints the decision; writes go=yes|no to GITHUB_OUTPUT

Free checks only. The Short may go out when it is 20:00-22:59 in London (the investigations' own window is closed by then, and
the upload still lands on the same London day), today's investigation is not half way through an upload, no desk Short is on
the channel today, and one is waiting in the queue. This file never touches dispatch/ or records/investigations.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

LONDON = ZoneInfo("Europe/London")
OPENS, CLOSES = 20, 23  # London hours
MARK = "[studio:T-"     # in the description of every trend/desk Short
ROOT = Path(__file__).resolve().parent.parent


def why_not(now: dt.datetime, investigation: str | None, uploads: list[dict], waiting: int) -> str:
    """'' when a desk Short may go out now, else the reason. uploads = [{published, description}] of the channel."""
    lon = now.astimezone(LONDON)
    if not OPENS <= lon.hour < CLOSES:
        return f"it is {lon:%H:%M} in London; desk Shorts go out between {OPENS}:00 and {CLOSES}:00"
    if investigation not in (None, "scheduled", "public"):
        return f"today's investigation is still '{investigation}'; leaving the channel alone"
    for u in uploads:
        day = dt.datetime.fromisoformat(u["published"].replace("Z", "+00:00")).astimezone(LONDON).date()
        if day == lon.date() and MARK in u["description"]:
            return "a desk Short is already on the channel today"
    if not waiting:
        return "the desk queue is empty"
    return ""


def _investigation(day: dt.date) -> str | None:
    f = ROOT / "records" / "investigations" / "releases" / f"{day.isoformat()}.json"
    return str(json.loads(f.read_text(encoding="utf-8")).get("state")) if f.exists() else None


def _uploads() -> list[dict]:
    from trend.youtube import _client

    yt = _client()
    ch = yt.channels().list(part="id,contentDetails", mine=True).execute()["items"][0]
    if ch["id"] != os.environ["YT_CHANNEL_ID"]:
        raise SystemExit("the signed-in channel is not What Hides Inside; refusing")
    items = yt.playlistItems().list(part="contentDetails", maxResults=25,
                                    playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"]).execute()["items"]
    ids = [i["contentDetails"]["videoId"] for i in items]
    got = yt.videos().list(part="snippet", id=",".join(ids)).execute()["items"] if ids else []
    return [{"published": v["snippet"]["publishedAt"], "description": v["snippet"].get("description", "")} for v in got]


def main() -> None:
    now = dt.datetime.now(dt.timezone.utc)
    q = ROOT / "records" / "trends" / "queue"
    waiting = len(list(q.glob("*.json"))) if q.exists() else 0
    state = _investigation(now.astimezone(LONDON).date())
    reason = why_not(now, state, [], waiting) or why_not(now, state, _uploads(), waiting)  # ask YouTube only when it matters
    print("go" if not reason else f"not now: {reason}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"go={'no' if reason else 'yes'}\n")


if __name__ == "__main__":
    sys.exit(main())
