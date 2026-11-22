# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Platform facts from vendors' own documentation or from a check on a real machine.

Each claim says whether 1 platform supports Kannada and English for 1 capability, with the page
or the local check that shows it. `kready check-claims` refetches every page and reports the
claims whose page no longer contains its evidence phrase.
"""

from __future__ import annotations

import html
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .http import Client

CREDIT = {"yes": 1.0, "partial": 0.5, "no": 0.0}
ANSWERS = (*CREDIT, "unclear")


@dataclass(frozen=True)
class Claim:
    capability: str
    platform: str
    kannada: str
    english: str
    source: str
    quote: str
    checked: str
    note: str = ""
    short: str = ""

    @property
    def name(self) -> str:
        """The short name for a 1-line summary, such as Windows for Windows 11 Narrator."""
        return self.short or self.platform

    def __post_init__(self) -> None:
        for answer in (self.kannada, self.english):
            if answer not in ANSWERS:
                raise ValueError(f"{self.platform}: {answer!r} is not one of {ANSWERS}")

    @property
    def counted(self) -> bool:
        return self.kannada in CREDIT and self.english in CREDIT


@dataclass(frozen=True)
class Tally:
    kannada: float
    english: float
    platforms: int
    unclear: tuple[str, ...]

    @property
    def kannada_share(self) -> float:
        return self.kannada / self.platforms

    @property
    def english_share(self) -> float:
        return self.english / self.platforms


def load(path: Path) -> list[Claim]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return [Claim(**{k: str(v) for k, v in row.items()}) for row in data["claim"]]


def tally(claims: list[Claim], capability: str) -> Tally:
    """Credit per platform: yes 1, partial 0.5, no 0. Unclear platforms are left out and listed."""
    rows = [c for c in claims if c.capability == capability]
    if not rows:
        raise ValueError(f"no claims for {capability}")
    counted = [c for c in rows if c.counted]
    return Tally(
        kannada=sum(CREDIT[c.kannada] for c in counted),
        english=sum(CREDIT[c.english] for c in counted),
        platforms=len(counted),
        unclear=tuple(c.platform for c in rows if not c.counted),
    )


def page_text(body: str) -> str:
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))


def stale(client: Client, claims: list[Claim], root: Path | None = None) -> list[tuple[Claim, str]]:
    """Claims whose source no longer shows their quote, with the reason. A source is a web page, or a
    committed file under `root` such as the macOS probe's output."""
    problems = []
    for claim in claims:
        if not claim.quote or claim.quote.startswith("absent from"):
            continue
        local = root / claim.source if root and not claim.source.startswith("http") else None
        if local is None and not claim.source.startswith("http"):
            continue
        try:
            text = local.read_text(encoding="utf-8") if local else page_text(client.get_text(claim.source))
        except Exception as error:
            problems.append((claim, f"fetch failed: {error}"))
            continue
        if _squash(claim.quote) not in _squash(text):
            problems.append((claim, "quote not found"))
    return problems


def _squash(text: str) -> str:
    return re.sub(r"[^\w]+", " ", text.casefold()).strip()
