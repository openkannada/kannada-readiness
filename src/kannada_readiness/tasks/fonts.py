# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Find a Kannada font that renders every letter."""

from __future__ import annotations

import csv
import io
import json
import re
import tomllib

from ..context import Context
from ..result import Side, Source, TaskResult
from ..scoring import from_shares

FONTQA = "tools/fontqa"
GOOGLE_FONTS = "https://fonts.google.com/metadata/fonts"
MODERN_GROUPS = frozenset({"syllable", "vowel", "cluster", "signed_cluster", "arkavattu"})
# Letters a modern text rarely uses: ಱ, ೞ, the vocalic L and LL vowels and signs, ೠ, ೄ, ೝ, ೳ, U+0CDC.
RARE = frozenset(
    {
        "U+0CB1",
        "U+0CDE",
        "U+0C8C",
        "U+0CE1",
        "U+0CE2",
        "U+0CE3",
        "U+0CE0",
        "U+0CC4",
        "U+0CDD",
        "U+0CF3",
        "U+0CDC",
    }
)
# Overlap is a candidate for a designer to look at, not a letter that fails to render.
NOT_RENDERING = frozenset({"missing_glyph", "notdef", "dotted_circle", "no_conjunct", "no_arkavattu", "indistinct"})


def face_id(font_id: str, filename: str) -> str:
    stem = filename.rsplit(".", 1)[0]
    return f"{font_id}--" + re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")


def upright_faces(font_id: str, filenames: list[str]) -> list[str]:
    return [face_id(font_id, f) for f in sorted(filenames) if "italic" not in f.lower()]


def modern(case: dict) -> bool:
    return case["group"] in MODERN_GROUPS and not RARE & set(case["codepoints"].split())


def failing_faces(failures: list[dict], modern_cases: set[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in failures:
        if row["case_id"] in modern_cases and NOT_RENDERING & set(row["failures"].split()):
            counts[row["face_id"]] = counts.get(row["face_id"], 0) + 1
    return counts


def _csv(ctx: Context, path: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(ctx.repo_file("kannadi", f"{FONTQA}/{path}").decode("utf-8"))))


def evaluate(ctx: Context) -> TaskResult:
    fonts = tomllib.loads(ctx.repo_file("kannadi", f"{FONTQA}/fonts.toml").decode("utf-8"))["font"]
    lock = json.loads(ctx.repo_file("kannadi", f"{FONTQA}/fonts.lock.json"))
    cases = {c["case_id"] for c in _csv(ctx, "results/cases.csv") if modern(c)}
    bad = failing_faces(_csv(ctx, "results/failures.csv"), cases)
    # The pool is every downloadable font fontqa tests; macOS system fonts have no files to lock.
    pool = [f for f in fonts if f["id"] in lock]
    failed = {
        f["name"]: sum(bad.get(face, 0) > 0 for face in upright_faces(f["id"], list(lock[f["id"]]))) for f in pool
    }
    passing = sorted(name for name, count in failed.items() if count == 0)
    google = sorted(f["name"] for f in pool if f["source"] == "Google Fonts")

    families = ctx.live_json_text(GOOGLE_FONTS)["familyMetadataList"]
    kannada_families = sorted(f["family"] for f in families if "kannada" in f["subsets"])
    latin_families = sum("latin" in f["subsets"] for f in families)
    if google != kannada_families:
        raise ValueError(f"fontqa tests {google}, Google Fonts lists {kannada_families}")

    share = len(passing) / len(pool)
    google_passing = sum(name in passing for name in google)
    broken = sorted(name for name, count in failed.items() if count)
    pin = ctx.pins.repos["kannadi"]
    return TaskResult(
        id="fonts",
        title="Find a Kannada font that renders every letter",
        question="Of the free Kannada fonts people download, how many draw every modern letter and conjunct correctly?",
        score=from_shares(share, 1.0),
        kannada=Side(round(share, 4), f"{len(passing)} of {len(pool)} fonts"),
        english=Side(1.0, "every Latin font"),
        line=f"{len(passing)} of {len(pool)} free Kannada fonts render every modern letter, including "
        f"{google_passing} of {len(google)} on Google Fonts.",
        basis="measured",
        method=f"fontqa shapes {len(cases):,} modern syllables, vowels and conjuncts with HarfBuzz. A font fails if "
        "any upright style has a missing glyph, a dotted circle, a broken conjunct or arkavattu, or draws 2 "
        "different strings the same.",
        sources=[Source("fontqa results in kannadi", pin.url, pin.ref), Source("Google Fonts catalog", GOOGLE_FONTS)],
        notes=[
            f"Fail: {', '.join(broken)}.",
            f"Choice is a separate gap: Google Fonts has {len(google)} Kannada families and {latin_families:,} Latin ones.",
            "Rare and old letters (ಱ, ೞ, ೝ, ೳ, U+0CDC, vocalic L) are left out; of the fonts tested, only Nanni "
            "has them all.",
            "An English writer gets every Latin font; Google Fonts' Latin subset covers the English alphabet by definition.",
        ],
        details={
            "fonts": {name: {"upright_styles_failing": count} for name, count in failed.items()},
            "modern_cases": len(cases),
            "google_fonts": {"kannada_families": len(kannada_families), "latin_families": latin_families},
        },
    )
