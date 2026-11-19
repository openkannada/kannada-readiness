# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Translate a paragraph."""

from __future__ import annotations

from ..context import Context
from ..result import TaskResult
from . import documented

CAPABILITY = "translation"
MICROSOFT = "https://api.cognitive.microsofttranslator.com/languages?api-version=3.0&scope=translation"
FIREFOX = "https://firefox.settings.services.mozilla.com/v1/buckets/main/collections/translations-models/records"


def live_checks(ctx: Context) -> dict[str, bool]:
    """Kannada support read from the 2 services with a public language API."""
    microsoft = "kn" in ctx.live_json(MICROSOFT)["translation"]
    records = ctx.live_json(FIREFOX)["data"]
    pairs = {
        (r["fromLang"], r["toLang"]) for r in records if r["fileType"] == "model" and not r.get("filter_expression")
    }
    return {
        "Microsoft Translator": microsoft,
        "Firefox built-in translation": {("en", "kn"), ("kn", "en")} <= pairs,
    }


def evaluate(ctx: Context) -> TaskResult:
    checks = live_checks(ctx)
    for claim in documented.rows(ctx, CAPABILITY):
        if claim.platform in checks and checks[claim.platform] != (claim.kannada == "yes"):
            raise ValueError(f"{claim.platform}: the live API disagrees with claims/platforms.toml")
    score, t = documented.platform_score(ctx, CAPABILITY)
    kannada, english = documented.sides(t, "services")
    missing = [c.name for c in documented.rows(ctx, CAPABILITY) if c.kannada == "no"]
    return TaskResult(
        id="translation",
        title="Translate a paragraph",
        question="Does the translator offer Kannada at all?",
        score=score,
        kannada=kannada,
        english=english,
        line=f"{documented.count(t.kannada, t.platforms).capitalize()} common translators "
        f"{documented.agree(t.kannada, 'offers', 'offer')} Kannada{documented.gaps(missing)}.",
        basis="documented",
        method="Each service's language list; Microsoft Translator and Firefox were read from their public APIs "
        "on the run date.",
        sources=documented.sources(ctx, CAPABILITY),
        notes=[
            "Translation quality is not scored yet. Method: translate the same English paragraphs into Kannada "
            "and back, and compare the round trip with the same test into a high-resource language."
        ],
        details={"services": documented.breakdown(ctx, CAPABILITY), "live": checks},
    )
