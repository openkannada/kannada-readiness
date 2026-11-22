# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Search a government PDF."""

from __future__ import annotations

from ..context import Context
from ..measure.gov_pdfs import english_counts, kannada_counts
from ..result import Side, Source, TaskResult
from ..scoring import from_shares


def evaluate(ctx: Context) -> TaskResult:
    kn = kannada_counts(ctx.data("gov-pdfs", "audit-pdfs.csv"))
    en = english_counts(ctx.data("gov-pdfs", "english-text-layers.jsonl"))
    kn_share, en_share = kn["clean"] / kn["with_text"], en["clean"] / en["with_text"]
    return TaskResult(
        id="gov-pdf-search",
        title="Search a government PDF",
        question="When a Karnataka government PDF has a text layer, does searching or copying it give the right words?",
        score=from_shares(kn_share, en_share),
        kannada=Side(round(kn_share, 4), f"{kn['clean']} of {kn['with_text']} PDFs"),
        english=Side(round(en_share, 4), f"{en['clean']} of {en['with_text']} PDFs"),
        line=f"{kn['clean']} of {kn['with_text']} Kannada PDFs give correct text when searched, "
        f"against {en['clean']} of {en['with_text']} English PDFs from the same sites.",
        basis="measured",
        method="552 PDFs sampled from 50 Karnataka government sites in November 2026. A Kannada PDF counts if its "
        "text is Unicode and under 15% of its words are broken; an English PDF if under 15% of its words are "
        "broken and 60% or more are dictionary words.",
        sources=[
            Source("Karnataka government PDF audit, PDF rows", "data/gov-pdfs/audit-pdfs.csv", "2026-11-19"),
            Source(
                "English text layers of the same sample",
                "data/gov-pdfs/english-text-layers.jsonl",
                "2026-11-19",
            ),
        ],
        notes=[
            f"{kn['legacy_or_mixed']} of the {kn['with_text']} Kannada PDFs store some or all of their text as legacy font codes; "
            "most of the rest lose their conjuncts when the text is extracted.",
            f"{kn['pdfs'] - kn['with_text'] - en['candidates']} of the {kn['pdfs']} PDFs are scans with no text "
            "layer; they are left out of both sides.",
            f"{en['unreadable'] + en['no_text']} more have a text layer that is not readable words in any language "
            "(some are Kannada in fonts with no Unicode map); they are left out too.",
            *(
                [f"{en['unreachable']} English PDFs could not be downloaded again and are left out."]
                if en["unreachable"]
                else []
            ),
        ],
        with_open_kannada="kannadi converts the legacy-coded text once it is copied out; the broken conjuncts need fixing where the PDFs are made.",
        details={"kannada": kn, "english": en},
    )
