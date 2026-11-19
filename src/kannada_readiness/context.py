# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Everything a task needs to compute its score."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import claims
from .http import Client
from .pins import Pins


@dataclass
class Context:
    root: Path
    cached: Client
    live: Client
    pins: Pins
    claims: list[claims.Claim]
    fetched: dict[str, str] = field(default_factory=dict)

    @classmethod
    def create(cls, root: Path, refresh_live: bool = True) -> Context:
        """`refresh_live=False` answers live sources from the last run's cache, for rerunning while
        working on the code without asking the APIs again."""
        cache = root / "cache" / "http"
        return cls(
            root=root,
            cached=Client(cache),
            live=Client(cache, refresh=refresh_live),
            pins=Pins.load(root / "sources.toml"),
            claims=claims.load(root / "claims" / "platforms.toml"),
        )

    def data(self, *parts: str) -> Path:
        return self.root.joinpath("data", *parts)

    def repo_file(self, pin: str, path: str) -> bytes:
        return self.pins.repos[pin].read(self.root, path)

    def repo_json(self, pin: str, path: str) -> object:
        return json.loads(self.repo_file(pin, path))

    def live_json(self, url: str) -> object:
        """A live API answer; its URL is recorded so the result says what was read."""
        self.fetched[url] = "live"
        return self.live.get_json(url)

    def live_text(self, url: str) -> str:
        self.fetched[url] = "live"
        return self.live.get_text(url)

    def live_json_text(self, url: str) -> object:
        """A live JSON answer that may start with an anti-hijacking prefix such as )]}'."""
        self.fetched[url] = "live"
        text = self.live.get_text(url)
        return json.loads(text[text.index("{") :])

    def download(self, name: str) -> Path:
        return self.pins.downloads[name].fetch(self.cached, self.root / "cache" / "downloads")
