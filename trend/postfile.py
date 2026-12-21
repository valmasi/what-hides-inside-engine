"""Post a finished, owner-approved Short on What Hides Inside (owner 2026-12-21: "yes post the weaver ant").

    python -m trend.postfile --dir private/uploads/<name>

The folder (in the private studio repo) holds video.mp4, post.json {title, description, tags, topic, ep_id} and,
optionally, captions.srt and cover.jpg. Same channel checks as the daily Short (trend/youtube.py). The post is recorded
in records/trends/covered.json as an extra, so it never takes the place of the day's own Short.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

from trend import youtube

REC = Path(__file__).resolve().parents[1] / "records" / "trends"


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--dir", required=True)
    d = Path(a.parse_args().dir)
    post = json.loads((d / "post.json").read_text(encoding="utf-8"))
    vid = youtube.upload_public(d / "video.mp4", post["title"], post["description"], post.get("tags", []), True,
                                d / "captions.srt", d / "cover.jpg")
    now = dt.datetime.now(dt.timezone.utc)
    f = REC / "covered.json"
    cov = json.loads(f.read_text()) if f.exists() else []
    cov.append({"date": now.strftime("%Y-%m-%d"), "ep_id": post.get("ep_id"), "topic": post.get("topic"), "route": "extra",
                "video_id": vid, "title": post["title"]})
    f.write_text(json.dumps(cov, indent=1, ensure_ascii=False))
    print(f"published https://youtube.com/shorts/{vid}")


if __name__ == "__main__":
    main()
