"""Public upload of the day's trend Short (owner 2026-12-15: "auto posting ... on its own"; 1 a day since 2026-12-20).

Gated by config/studio.yml: switches.trend_daily and approvals.trend_auto_publish must both be true, the studio must not
be paused, and the signed-in channel must be What Hides Inside. Secrets (engine repo, environment `publish`):
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, YT_CHANNEL_ID.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from studio.policy import PolicyError, load_policy, require_not_paused


def require_trend_publish() -> None:
    pol = load_policy()
    require_not_paused(pol)
    if not pol["switches"].get("trend_daily"):
        raise PolicyError("switches.trend_daily is off")
    if not pol["approvals"].get("trend_auto_publish"):
        raise PolicyError("approvals.trend_auto_publish is off")


def _client():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload_public(video: Path, title: str, description: str, tags: list[str], synthetic: bool,
                  captions: Path | None = None, thumb: Path | None = None) -> str:
    require_trend_publish()
    from googleapiclient.http import MediaFileUpload

    yt = _client()
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != os.environ["YT_CHANNEL_ID"]:
        raise PolicyError("the signed-in channel is not What Hides Inside; refusing")
    body = {
        "snippet": {"title": title[:100], "description": description[:4900], "tags": tags[:12], "categoryId": "27",
                    "defaultLanguage": "en-GB", "defaultAudioLanguage": "en-GB"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": synthetic},
    }
    req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(str(video), chunksize=16 << 20, resumable=True))
    resp, tries = None, 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except Exception:  # bounded retry on transient upload errors
            tries += 1
            if tries > 5:
                raise
            time.sleep(2 ** tries)
    vid = resp["id"]
    for what, fn in (("captions", lambda: captions and captions.exists() and yt.captions().insert(
                         part="snippet", body={"snippet": {"videoId": vid, "language": "en-GB", "name": "English (UK)"}},
                         media_body=MediaFileUpload(str(captions))).execute()),
                     ("cover", lambda: thumb and thumb.exists() and yt.thumbnails().set(
                         videoId=vid, media_body=MediaFileUpload(str(thumb))).execute())):
        try:
            fn()
        except Exception as e:  # noqa: BLE001 - the video is up; a missing extra is reported, not fatal
            print(f"  {what} not set ({type(e).__name__})")
    return vid


def make_private(video_id: str) -> None:
    """Take an earlier trend Short out of public view when a corrected version replaces it (kept, not deleted)."""
    require_trend_publish()
    yt = _client()
    item = yt.videos().list(part="status", id=video_id).execute()["items"][0]
    st = item["status"]
    st["privacyStatus"] = "private"
    yt.videos().update(part="status", body={"id": video_id, "status": {k: st[k] for k in ("privacyStatus", "selfDeclaredMadeForKids", "embeddable", "license", "publicStatsViewable") if k in st}}).execute()
