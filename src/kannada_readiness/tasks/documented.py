# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Shared steps for tasks scored from platform claims."""

from __future__ import annotations

from ..claims import CREDIT, Claim, Tally, tally
from ..context import Context
from ..result import Side, Source
from ..scoring import from_shares


def rows(ctx: Context, capability: str) -> list[Claim]:
    return [c for c in ctx.claims if c.capability == capability]


def platform_score(ctx: Context, capability: str) -> tuple[float, Tally]:
    counted = tally(ctx.claims, capability)
    return from_shares(counted.kannada_share, counted.english_share), counted


def sides(t: Tally, noun: str) -> tuple[Side, Side]:
    def phrase(credit: float) -> str:
        shown = f"{credit:g}"
        return f"{shown} of {t.platforms} {noun}"

    return Side(round(t.kannada_share, 4), phrase(t.kannada)), Side(round(t.english_share, 4), phrase(t.english))


def sources(ctx: Context, capability: str) -> list[Source]:
    return [
        Source(c.platform, c.source if c.source.startswith("http") else "", c.checked) for c in rows(ctx, capability)
    ]


def breakdown(ctx: Context, capability: str) -> list[dict]:
    return [
        {"platform": c.platform, "kannada": c.kannada, "english": c.english, "note": c.note}
        for c in rows(ctx, capability)
    ]


def unclear_note(t: Tally) -> list[str]:
    if not t.unclear:
        return []
    return [f"Not scored until checked on a device: {', '.join(t.unclear)}."]


def yes(c: Claim) -> bool:
    return CREDIT.get(c.kannada, 0) == 1


def listed(names: list[str]) -> str:
    """none; Windows; Windows and macOS; Windows, macOS and iOS."""
    if not names:
        return "none"
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def count(credit: float, total: int) -> str:
    """all 6, none of 5, or 4 of 5."""
    if credit == total:
        return f"all {total}"
    if credit == 0:
        return f"none of {total}"
    return f"{credit:g} of {total}"


def agree(credit: float, singular: str, plural: str) -> str:
    """The verb form for a count: 1 tool understands, 2 tools understand."""
    return singular if credit == 1 else plural


def gaps(names: list[str], verb: str = "does") -> str:
    """The clause naming who lacks it, or an empty string when nobody does."""
    if not names:
        return ""
    plural = {"does": "do", "has": "have"}[verb]
    return f"; {listed(names)} {verb if len(names) == 1 else plural} not"
