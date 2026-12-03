"""Durable private storage through the studio gateway Worker (R2 bucket claude-animation-studio).

Uploads are idempotent: an object whose stored sha256 already matches is skipped. Large files use
multipart (64 MB parts). After upload the stored size and checksum are read back and verified.
"""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

from .qa import sha256

PART = 64 * 1024 * 1024
UA = "ai-animation-studio/1.0 (+github.com/valmasi/ai-animation-studio)"  # Cloudflare blocks the default Python-urllib UA


class Gateway:
    def __init__(self, url: str | None = None, token: str | None = None):
        self.url = (url or os.environ["STUDIO_GATEWAY_URL"]).rstrip("/")
        self.token = token or os.environ["STUDIO_UPLOAD_TOKEN"]

    def _req(self, method: str, path: str, params: dict, data=None, headers=None, retries=4):
        q = urllib.parse.urlencode(params)
        for attempt in range(retries):
            try:
                req = urllib.request.Request(f"{self.url}{path}?{q}", data=data, method=method,
                                             headers={"Authorization": f"Bearer {self.token}", "User-Agent": UA, **(headers or {})})
                with urllib.request.urlopen(req, timeout=300) as r:
                    return json.loads(r.read() or b"{}")
            except urllib.error.HTTPError as e:
                if e.code == 404 and path == "/api/head":
                    return None
                if e.code < 500 or attempt == retries - 1:
                    raise
            except (urllib.error.URLError, TimeoutError):
                if attempt == retries - 1:
                    raise
            time.sleep(2 ** attempt)  # bounded exponential backoff

    def head(self, key: str):
        return self._req("GET", "/api/head", {"key": key})

    def put(self, path: Path, key: str) -> dict:
        digest = sha256(path)
        h = self.head(key)
        if h and h.get("sha256") == digest:
            return {"key": key, "skipped": True, "sha256": digest, "size": h["size"]}
        size = path.stat().st_size
        if size <= PART:
            self._req("PUT", "/api/put", {"key": key}, data=path.read_bytes(), headers={"x-sha256": digest})
        else:
            up = self._req("POST", "/api/mpu/create", {"key": key}, headers={"x-sha256": digest})
            parts = []
            try:
                with open(path, "rb") as f:
                    for n in range(1, 10000):
                        chunk = f.read(PART)
                        if not chunk:
                            break
                        parts.append(self._req("PUT", "/api/mpu/part", {"key": key, "uploadId": up["uploadId"], "part": n}, data=chunk))
                self._req("POST", "/api/mpu/complete", {"key": key, "uploadId": up["uploadId"]},
                          data=json.dumps({"parts": parts}).encode(), headers={"content-type": "application/json"})
            except Exception:
                self._req("POST", "/api/mpu/abort", {"key": key, "uploadId": up["uploadId"]})
                raise
        h = self.head(key)
        if not h or h["size"] != size or h.get("sha256") != digest:
            raise RuntimeError(f"Verification failed for {key}: {h}")
        return {"key": key, "sha256": digest, "size": size, "verified": True}

    def get(self, key: str, dest: Path) -> Path:
        req = urllib.request.Request(f"{self.url}/api/get?{urllib.parse.urlencode({'key': key})}",
                                     headers={"Authorization": f"Bearer {self.token}", "User-Agent": UA})
        dest.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        return dest

    def sign(self, prefix: str, ttl: int = 7 * 86400) -> str:
        return self._req("GET", "/api/sign", {"prefix": prefix, "ttl": ttl})["url"]

    def usage(self) -> dict:
        return self._req("GET", "/api/usage", {})
