# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""OCR a printed page, and an old book page."""

from __future__ import annotations

import json
from collections.abc import Callable

from ..context import Context
from ..measure import ocr_kannada
from ..result import Side, Source, TaskResult
from ..scoring import from_errors
from . import documented

STOCK = "tesseract-kan-psm3"
OPEN_KANNADA = "tesseract-kan_ft_ofl3-psm3"

TASKS = {
    "modern": ("ocr-print", "OCR a printed page", "a page printed since 1950"),
    "old": ("ocr-old-book", "OCR an old book page", "a page printed between 1848 and 1948"),
}


def kannada_scores(ctx: Context, pages: list[dict], system: str) -> dict[str, dict]:
    outputs = ctx.repo_file("ocr_benchmark", ocr_kannada.PREDICTIONS.format(system=system)).decode("utf-8")
    return ocr_kannada.scores(pages, outputs)


def by_resolution(ctx: Context, pages: list[dict], subset: str) -> tuple[float, float]:
    """Kannada word error rate on scans read 1200 pixels wide or more, and on narrower ones."""
    widths = json.loads(ctx.data("ocr-english", "kannada-widths.json").read_text(encoding="utf-8"))
    outputs = ctx.repo_file("ocr_benchmark", ocr_kannada.PREDICTIONS.format(system=STOCK)).decode("utf-8")
    sharp = [p for p in pages if widths[p["id"]] >= 1200]
    coarse = [p for p in pages if widths[p["id"]] < 1200]
    return ocr_kannada.scores(sharp, outputs)[subset]["wer"], ocr_kannada.scores(coarse, outputs)[subset]["wer"]


def _task(subset: str) -> Callable[[Context], TaskResult]:
    task_id, title, what = TASKS[subset]

    def evaluate(ctx: Context) -> TaskResult:
        pages = ocr_kannada.gold_pages(ctx.repo_file("ocr_benchmark", ocr_kannada.GOLD).decode("utf-8"))
        kn = kannada_scores(ctx, pages, STOCK)[subset]
        tuned = kannada_scores(ctx, pages, OPEN_KANNADA)[subset]
        english = json.loads(ctx.data("ocr-english", "scores.json").read_text(encoding="utf-8"))
        en, en_matched = english[subset], english["matched_pitch"][subset]
        sharp, coarse = by_resolution(ctx, pages, subset)
        pin = ctx.pins.repos["ocr_benchmark"]
        available = [c.platform for c in documented.rows(ctx, "ocr") if documented.yes(c)]
        return TaskResult(
            id=task_id,
            title=title,
            question=f"How many words does free OCR get wrong on {what}?",
            score=from_errors(kn["wer"], en["wer"]),
            kannada=Side(round(kn["wer"], 4), f"{kn['wer']:.0%} of words wrong"),
            english=Side(round(en["wer"], 4), f"{en['wer']:.0%} of words wrong"),
            line=f"Tesseract gets {kn['wer']:.0%} of Kannada words wrong and {en['wer']:.0%} of English words, "
            f"so Kannada needs {kn['wer'] / en['wer']:.1f} times the corrections.",
            basis="measured",
            method=f"Tesseract 5 with its stock model, default page mode, on validated Wikisource pages at the "
            f"resolution Wikisource serves: {kn['pages']} Kannada pages from {kn['books']} books (kannada-ocr-benchmark) "
            f"and {en['pages']} English pages from {en['books']} printed books, both scored the same way.",
            sources=[
                Source("kannada-ocr-benchmark gold pages and Tesseract outputs", pin.url, pin.ref),
                Source("English Wikisource control pages", "data/ocr-english/pages.jsonl", "2026-11-19"),
                *documented.sources(ctx, "ocr"),
            ],
            notes=[
                f"Resolution does not explain the gap: Kannada pages scanned 1200 pixels wide or more get {sharp:.0%} of "
                f"words wrong, narrower ones {coarse:.0%}. English pages shrunk to the Kannada scans' line spacing get "
                f"{en_matched['wer']:.0%} wrong, which would make this score {from_errors(kn['wer'], en_matched['wer']):.0f}.",
                f"Character error rate: Kannada {kn['cer']:.1%}, English {en['cer']:.1%}.",
                f"95% intervals for word errors, resampling books: Kannada {kn['wer_95'][0]:.0%} to "
                f"{kn['wer_95'][1]:.0%}, English {en['wer_95'][0]:.0%} to {en['wer_95'][1]:.0%}.",
                "Paid OCR services are not measured yet. "
                f"Consumer tools that read Kannada: {', '.join(available) or 'none confirmed'}.",
            ],
            with_open_kannada=f"Open Kannada's fine-tuned Tesseract model gets {tuned['wer']:.0%} of Kannada words wrong.",
            details={
                "kannada": kn,
                "kannada_open_kannada": tuned,
                "english": en,
                "english_matched_pitch": en_matched,
                "kannada_by_width": {"1200_or_more": sharp, "under_1200": coarse},
                "consumer_tools": documented.breakdown(ctx, "ocr"),
            },
        )

    return evaluate


evaluate_print = _task("modern")
evaluate_old = _task("old")
