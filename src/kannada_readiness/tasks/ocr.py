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


def native(ctx: Context, pages: list[dict], subset: str) -> float:
    """Stock Tesseract's word error rate on the benchmark's own scans, 500 to 1280 pixels wide."""
    outputs = ctx.repo_file("ocr_benchmark", ocr_kannada.PREDICTIONS.format(system=STOCK)).decode("utf-8")
    return ocr_kannada.scores(pages, outputs)[subset]["wer"]


def _task(subset: str) -> Callable[[Context], TaskResult]:
    task_id, title, what = TASKS[subset]

    def evaluate(ctx: Context) -> TaskResult:
        pages = ocr_kannada.gold_pages(ctx.repo_file("ocr_benchmark", ocr_kannada.GOLD).decode("utf-8"))
        measured = json.loads(ctx.data("ocr-kannada", "scores.json").read_text(encoding="utf-8"))
        if measured["benchmark_ref"] != ctx.pins.repos["ocr_benchmark"].ref:
            raise ValueError("data/ocr-kannada is from another benchmark ref; rerun kready measure ocr-english")
        kn, tuned = measured["stock"][subset], measured["open_kannada"][subset]
        en = json.loads(ctx.data("ocr-english", "scores.json").read_text(encoding="utf-8"))[subset]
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
            method=f"Tesseract 5 with its stock model and default page mode, on validated Wikisource pages read "
            f"at 1280 pixels: {kn['pages']} Kannada pages from {kn['books']} books (kannada-ocr-benchmark's gold "
            f"set) and {en['pages']} English pages from {en['books']} printed books, both scored the same way.",
            sources=[
                Source("kannada-ocr-benchmark gold pages", pin.url, pin.ref),
                Source("Kannada outputs at 1280 pixels", "data/ocr-kannada/", "2026-11-19"),
                Source("English Wikisource control pages", "data/ocr-english/pages.jsonl", "2026-11-19"),
                *documented.sources(ctx, "ocr"),
            ],
            notes=[
                f"On the benchmark's own scans, 500 to 1280 pixels wide, Kannada gets {native(ctx, pages, subset):.0%} "
                "of words wrong, so the narrower scans are not what makes Kannada harder.",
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
                "consumer_tools": documented.breakdown(ctx, "ocr"),
            },
        )

    return evaluate


evaluate_print = _task("modern")
evaluate_old = _task("old")
