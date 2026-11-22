# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Hear a screen reader read Kannada."""

from __future__ import annotations

from ..context import Context
from ..result import TaskResult
from . import documented

CAPABILITY = "screen_reader"


def evaluate(ctx: Context) -> TaskResult:
    score, t = documented.platform_score(ctx, CAPABILITY)
    kannada, english = documented.sides(t, "platforms")
    missing = [c.name for c in documented.rows(ctx, CAPABILITY) if c.kannada == "no"]
    return TaskResult(
        id="screen-reader",
        title="Hear a screen reader read Kannada",
        question="Can the platform's own screen reader speak Kannada with a voice it ships or downloads for free?",
        score=score,
        kannada=kannada,
        english=english,
        line=f"{documented.count(t.kannada, t.platforms).capitalize()} built-in screen readers "
        f"{documented.agree(t.kannada, 'speaks', 'speak')} Kannada{documented.gaps(missing)}.",
        basis="documented",
        method="Vendor language lists for Narrator, VoiceOver on macOS and iOS, TalkBack, ChromeVox and Orca; "
        "the macOS voice was checked on a Mac.",
        sources=documented.sources(ctx, CAPABILITY),
        notes=[
            *documented.unclear_note(t),
            "Voice quality is not scored yet. Linux uses eSpeak NG, whose Kannada rules last changed in 2013. "
            "Method: native listeners rate the same 50 sentences on each platform, and word error rate when a "
            "speech recognizer transcribes the voice.",
        ],
        details={"platforms": documented.breakdown(ctx, CAPABILITY)},
    )
