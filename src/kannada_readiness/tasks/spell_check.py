# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Spell-check a letter."""

from __future__ import annotations

import json

from ..context import Context
from ..result import Side, Source, TaskResult
from ..scoring import from_errors
from . import documented


def evaluate(ctx: Context) -> TaskResult:
    m = json.loads(ctx.data("spelling", "wmt24pp-false-alarms.json").read_text(encoding="utf-8"))
    kn, en, ok = (
        m["kannada"]["rejected_share"],
        m["english"]["rejected_share"],
        m["kannada_open_kannada"]["rejected_share"],
    )
    available = [c.platform for c in documented.rows(ctx, "spell_check") if documented.yes(c)]
    return TaskResult(
        id="spell-check",
        title="Spell-check a letter",
        question="How many correctly spelled words does the spell checker wrongly flag?",
        score=from_errors(kn, en),
        kannada=Side(round(kn, 4), f"{kn:.0%} of words flagged"),
        english=Side(round(en, 4), f"{en:.0%} of words flagged"),
        line=f"On the same correct text, the Kannada dictionary flags {kn:.0%} of words and the English one {en:.0%}.",
        basis="measured",
        method=f"Hunspell with LibreOffice's kn_IN and en_US dictionaries on the {m['segments']} professionally "
        "translated segments of WMT24++ (Apache 2.0). Nearly every flagged word is a false alarm.",
        sources=[
            Source(
                "LibreOffice dictionaries",
                "https://github.com/LibreOffice/dictionaries",
                "c0865a85eb67dc377f2cf8e8fe2c4fa9e53f0dcb",
            ),
            Source(
                "WMT24++ en-kn_IN",
                "https://huggingface.co/datasets/google/wmt24pp",
                "fd7405c06494bc66a57b25f55d217a72f96e60dc",
            ),
            *documented.sources(ctx, "spell_check"),
        ],
        notes=[
            "Correct words flagged include ಆದ್ದರಿಂದ (therefore), ಹೇಳಿದರು (said) and ಮೊದಲ (first).",
            f"Built-in Kannada spell checking: {', '.join(available) or 'none'}. Word's Kannada checker is not measured.",
        ],
        with_open_kannada=f"Open Kannada's kn_IN dictionary flags {ok:.0%} of the same words; it is not shipped anywhere yet.",
        details={"measurement": m, "platforms": documented.breakdown(ctx, "spell_check")},
    )
