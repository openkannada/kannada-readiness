# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A slow, cached HTTP client: 1 request per second per host, and a log of every request."""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

USER_AGENT = "kannada-readiness/0.1 (+https://github.com/openkannada/kannada-readiness)"


class Client:
    def __init__(self, cache: Path, refresh: bool = False, delay: float = 1.0) -> None:
        self.cache, self.refresh, self.delay = cache, refresh, delay
        self.cache.mkdir(parents=True, exist_ok=True)
        self._last: dict[str, float] = {}

    def _path(self, url: str) -> Path:
        return self.cache / hashlib.sha256(url.encode()).hexdigest()

    def _wait(self, host: str) -> None:
        pause = self.delay - (time.monotonic() - self._last.get(host, 0.0))
        if pause > 0:
            time.sleep(pause)
        self._last[host] = time.monotonic()

    def get(self, url: str, timeout: float = 60) -> bytes:
        """The body of a GET, from the cache unless `refresh` is set."""
        path = self._path(url)
        if path.exists() and not self.refresh:
            return path.read_bytes()
        body = self._fetch(url, timeout)
        path.write_bytes(body)
        self._log(url, len(body))
        return body

    def fetch(self, url: str, timeout: float = 60) -> bytes:
        """A GET that is paced and logged like the others but not cached, for large one-off files."""
        body = self._fetch(url, timeout)
        self._log(url, len(body))
        return body

    def _log(self, url: str, size: int) -> None:
        with (self.cache / "requests.jsonl").open("a", encoding="utf-8") as log:
            log.write(json.dumps({"url": url, "at": now(), "bytes": size}) + "\n")

    def _fetch(self, url: str, timeout: float, attempts: int = 4) -> bytes:
        """GET with a pause before each request; a 429 or 503 waits for Retry-After, then tries again."""
        for attempt in range(attempts):
            self._wait(urllib.parse.urlsplit(url).netloc)
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    return response.read()
            except urllib.error.HTTPError as error:
                if error.code not in (429, 503) or attempt == attempts - 1:
                    raise
                time.sleep(retry_after(error.headers.get("Retry-After"), attempt))
        raise AssertionError("unreachable")

    def get_json(self, url: str) -> object:
        return json.loads(self.get(url))

    def get_text(self, url: str) -> str:
        return self.get(url).decode("utf-8")

    def forget(self, url: str) -> None:
        self._path(url).unlink(missing_ok=True)


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def retry_after(header: str | None, attempt: int) -> float:
    """Seconds to wait: the server's Retry-After when it gives seconds, else 15, 30, 60."""
    if header and header.strip().isdigit():
        return min(float(header), 300.0)
    return 15.0 * 2**attempt
