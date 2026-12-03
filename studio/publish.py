"""YouTube private upload (§20). Every call is gated by policy.require_upload(); with today's
config/studio.yml it refuses. Idempotent: the master's sha256 is stored in the video description
footer and in records/uploads.json, so a re-run never uploads the same master twice.

Secrets (GitHub environment `publish`, never in the repo): YT_CLIENT_ID, YT_CLIENT_SECRET,
YT_REFRESH_TOKEN, YT_CHANNEL_ID. Scope: https://www.googleapis.com/auth/youtube.upload
(+ youtube.force-ssl for captions).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from .policy import PolicyError, require_upload
from .qa import sha256

RECORD = Path("records/uploads.json")


def _records() -> dict:
    return json.loads(RECORD.read_text()) if RECORD.exists() else {}


def _client():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload_private(job_id: str, video: Path, meta: dict, captions: Path | None = None, thumb: Path | None = None) -> dict:
    require_upload(job_id, "private")
    digest = sha256(video)
    recs = _records()
    if digest in recs:
        return {"skipped": True, "reason": "same master already uploaded", **recs[digest]}
    from googleapiclient.http import MediaFileUpload

    yt = _client()
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != os.environ["YT_CHANNEL_ID"]:
        raise PolicyError(f"Authorised channel {me} is not the configured channel; refusing.")
    body = {
        "snippet": {"title": meta["title"], "description": meta["description"] + f"\n\n[studio:{job_id}:{digest[:16]}]",
                    "tags": meta.get("tags", []), "categoryId": "27", "defaultLanguage": "en-GB", "defaultAudioLanguage": "en-GB"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": bool(meta.get("synthetic", True))},
    }
    req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(str(video), chunksize=16 << 20, resumable=True))
    resp, tries = None, 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except Exception:  # bounded retry with backoff on transient errors
            tries += 1
            if tries > 5:
                raise
            time.sleep(2 ** tries)
    vid = resp["id"]
    if captions and captions.exists():
        yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "en-GB", "name": "English (UK)"}},
                             media_body=MediaFileUpload(str(captions))).execute()
    if thumb and thumb.exists():
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
    recs[digest] = {"job": job_id, "video_id": vid, "privacy": "private", "uploaded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(recs, indent=1))
    return recs[digest]
