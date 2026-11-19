# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Open an old Nudi or Baraha file."""

from __future__ import annotations

from ..context import Context
from ..measure.gov_pdfs import kannada_counts
from ..result import TaskResult
from . import documented

CAPABILITY = "legacy_files"


def evaluate(ctx: Context) -> TaskResult:
    score, t = documented.platform_score(ctx, CAPABILITY)
    kannada, english = documented.sides(t, "tools")
    audit = kannada_counts(ctx.data("gov-pdfs", "audit-pdfs.csv"))
    return TaskResult(
        id="legacy-files",
        title="Open an old Nudi or Baraha file",
        question="Does a common document tool turn an old Nudi or Baraha file into readable, searchable Kannada?",
        score=score,
        kannada=kannada,
        english=english,
        line=f"{documented.count(t.kannada, t.platforms).capitalize()} common document tools "
        f"{documented.agree(t.kannada, 'converts', 'convert')} Nudi or Baraha "
        "text; an old English file opens in all of them.",
        basis="documented",
        method="Each tool's documentation, searched for a built-in legacy Kannada converter. "
        "Without one, a Nudi file shows Latin gibberish such as PÀ£ÁðlPÀ for ಕರ್ನಾಟಕ.",
        sources=documented.sources(ctx, CAPABILITY),
        notes=[
            f"The problem is current: {audit['legacy_or_mixed']} of {audit['with_text']} Karnataka government PDFs with Kannada text, "
            "sampled in November 2026, store some or all of it as legacy font codes.",
            "A 'no' records that the vendor documents no converter; a device check would confirm it.",
        ],
        with_open_kannada="Open Kannada's kannadi converter reads Nudi and Baraha, but no common tool has it built in yet.",
        details={"tools": documented.breakdown(ctx, CAPABILITY), "audit": audit},
    )
