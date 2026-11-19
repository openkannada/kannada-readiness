# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Dictate a message."""

from __future__ import annotations

from ..context import Context
from ..result import Source, TaskResult
from . import documented

CAPABILITY = "dictation"
COMMON_VOICE = "https://commonvoice.mozilla.org/api/v1/stats/languages"


def evaluate(ctx: Context) -> TaskResult:
    score, t = documented.platform_score(ctx, CAPABILITY)
    kannada, english = documented.sides(t, "platforms")
    voice = next(r for r in ctx.live_json(COMMON_VOICE) if r["locale"] == "kn")
    sentences = voice["sentencesCount"]
    have = [c.name for c in documented.rows(ctx, CAPABILITY) if documented.yes(c)]
    missing = [c.name for c in documented.rows(ctx, CAPABILITY) if c.kannada == "no"]
    return TaskResult(
        id="dictation",
        title="Dictate a message",
        question="Does the platform's built-in dictation understand Kannada?",
        score=score,
        kannada=kannada,
        english=english,
        line=f"{t.kannada:g} of {t.platforms} platforms take Kannada dictation ({documented.listed(have)}); {documented.do_not(missing)}.",
        basis="documented",
        method="Vendor language lists for Windows voice typing, Apple Dictation on macOS and iOS, Gboard voice "
        "typing and ChromeOS dictation; the macOS speech recognizer was checked on a Mac.",
        sources=[*documented.sources(ctx, CAPABILITY), Source("Common Voice language statistics", COMMON_VOICE)],
        notes=[
            *documented.unclear_note(t),
            f"Open speech data: Kannada is {'live' if voice['is_contributable'] else 'not live'} on Common Voice, "
            f"with {voice['localizedPercentage']}% of its site translated and {sentences['currentCount']:,} of "
            f"{sentences['targetSentenceCount']:,} sentences needed.",
            "Recognition accuracy is not scored yet. Method: word error rate on the same read sentences in both "
            "languages, once an open Kannada test set exists.",
        ],
        details={"platforms": documented.breakdown(ctx, CAPABILITY), "common_voice": voice},
    )
