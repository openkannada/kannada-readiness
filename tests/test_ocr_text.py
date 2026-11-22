# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import json

from kannada_readiness.measure.ocr_kannada import gold_pages
from kannada_readiness.measure.ocr_text import era, full_width, normalize, score_page, summary


def test_eras_match_the_kannada_benchmark():
    assert (era(1950), era(1948), era(1949), era(1847)) == ("modern", "old", None, None)


def test_one_normalization_for_both_languages():
    assert normalize("\u201cGood\u201d govern-\nment \u2014 done") == '"Good" government - done'
    assert normalize("\u201cಕನ್ನಡ\u201d ಸ೦ಘ") == '"ಕನ್ನಡ" ಸಂಘ'


def test_scores_sum_errors_over_pages():
    pages = [score_page("a", "one two three four", "one too three four"), score_page("b", "five six", "five six")]
    result = summary(pages)
    assert (result["pages"], result["books"], result["wer"]) == (2, 2, 1 / 6)


def test_gold_pages_keep_validated_modern_and_old_pages():
    rows = [
        {"id": "a", "quality": "validated", "subset": "modern"},
        {"id": "b", "quality": "proofread", "subset": "old"},
        {"id": "c", "quality": "validated", "subset": "degraded"},
        {"id": "d", "quality": "validated", "subset": "old"},
    ]
    assert [p["id"] for p in gold_pages("\n".join(json.dumps(r) for r in rows))] == ["a", "d"]


def test_full_width_asks_for_the_same_page_at_1280_pixels():
    url = "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a9/B.pdf/page26-500px-B.pdf.jpg"
    assert full_width(url) == "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a9/B.pdf/page26-1280px-B.pdf.jpg"


def test_ocr_task_refuses_measurements_from_another_benchmark_ref(tmp_path):
    from types import SimpleNamespace

    import pytest

    from kannada_readiness.tasks import ocr

    (tmp_path / "ocr-kannada").mkdir()
    (tmp_path / "ocr-kannada" / "scores.json").write_text(json.dumps({"benchmark_ref": "old"}))
    ctx = SimpleNamespace(
        repo_file=lambda pin, path: b"",
        data=lambda *parts: tmp_path.joinpath(*parts),
        pins=SimpleNamespace(repos={"ocr_benchmark": SimpleNamespace(ref="new")}),
    )
    with pytest.raises(ValueError, match="another benchmark ref"):
        ocr.evaluate_print(ctx)
