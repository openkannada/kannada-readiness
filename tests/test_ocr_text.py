# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import json
from collections import Counter

import numpy as np

from kannada_readiness.measure.ocr_kannada import gold_pages
from kannada_readiness.measure.ocr_text import era, line_pitch, normalize, quantile_plan, score_page, summary


def test_eras_match_the_kannada_benchmark():
    assert (era(1950), era(1948), era(1949), era(1847)) == ("modern", "old", None, None)


def test_one_normalization_for_both_languages():
    assert normalize("“Good” govern-\nment — done") == '"Good" government - done'
    assert normalize("“ಕನ್ನಡ” ಸ೦ಘ") == '"ಕನ್ನಡ" ಸಂಘ'


def test_scores_sum_errors_over_pages():
    pages = [score_page("a", "one two three four", "one too three four"), score_page("b", "five six", "five six")]
    result = summary(pages)
    assert (result["pages"], result["books"], result["wer"]) == (2, 2, 1 / 6)


def test_quantile_plan_copies_the_kannada_spread():
    plan = quantile_plan([500, 500, 500, 1280], [f"page {i}" for i in range(8)])
    assert Counter(plan.values()) == {500: 6, 1280: 2}


def test_gold_pages_keep_validated_pages_and_fold_degraded_into_their_era():
    rows = [
        {"id": "a", "quality": "validated", "year": 1967, "subset": "degraded"},
        {"id": "b", "quality": "proofread", "year": 1900, "subset": "old"},
        {"id": "c", "quality": "validated", "year": 1949, "subset": "old"},
        {"id": "d", "quality": "validated", "year": 1900, "subset": "old"},
    ]
    pages = gold_pages("\n".join(json.dumps(r) for r in rows))
    assert [(p["id"], p["era"]) for p in pages] == [("a", "modern"), ("d", "old")]


def test_line_pitch_finds_the_spacing_of_text_lines():
    page = np.full((400, 300), 255, dtype=np.uint8)
    for top in range(20, 380, 24):
        page[top : top + 10, 30:270] = 0
    assert line_pitch(page) == 24
