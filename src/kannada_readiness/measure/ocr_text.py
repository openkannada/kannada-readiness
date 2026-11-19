# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""1 normalization and 1 scorer for OCR output in both languages, so neither side is graded more kindly."""

from __future__ import annotations

import hashlib
import random
import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from rapidfuzz.distance import Levenshtein

NORMALIZATION = "nfc-zw-anusvara-quotes-v1"
ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿­"))
QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-"})
ANUSVARA_LOOKALIKE = re.compile(r"(?<=[ಀ-೥])[೦o]")
LINE_END_HYPHEN = re.compile(r"(?<=\S)[-‐‑]\s*\n\s*(?=\S)")
WHITESPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    """kannada-ocr-benchmark's nfc-zw-anusvara-v1, plus curly quotes and dashes folded to ASCII.

    The anusvara rule (a Kannada zero or Latin o right after a Kannada letter reads as ಂ) cannot
    touch English text, and the quote folding is the same for both languages.
    """
    text = unicodedata.normalize("NFC", text).translate(ZERO_WIDTH).translate(QUOTES)
    text = ANUSVARA_LOOKALIKE.sub("ಂ", text)
    text = LINE_END_HYPHEN.sub("", text)
    return WHITESPACE.sub(" ", text).strip()


def era(year: int) -> str | None:
    """Modern print is 1950 and later, old print 1848 to 1948, as in kannada-ocr-benchmark."""
    if year >= 1950:
        return "modern"
    if 1848 <= year <= 1948:
        return "old"
    return None


@dataclass(frozen=True)
class PageScore:
    book: str
    chars: int
    char_errors: int
    words: int
    word_errors: int


def score_page(book: str, reference: str, output: str) -> PageScore:
    ref, out = normalize(reference), normalize(output)
    return PageScore(
        book=book,
        chars=len(ref),
        char_errors=Levenshtein.distance(ref, out),
        words=len(ref.split()),
        word_errors=Levenshtein.distance(ref.split(), out.split()),
    )


def cer(scores: Sequence[PageScore]) -> float:
    return sum(s.char_errors for s in scores) / sum(s.chars for s in scores)


def wer(scores: Sequence[PageScore]) -> float:
    return sum(s.word_errors for s in scores) / sum(s.words for s in scores)


def interval(scores: Sequence[PageScore], metric=wer, rounds: int = 2000, seed: int = 0) -> tuple[float, float]:
    """A 95% interval from resampling whole books: pages of 1 book share a typeface and a scan."""
    books: dict[str, list[PageScore]] = {}
    for s in scores:
        books.setdefault(s.book, []).append(s)
    groups = [books[b] for b in sorted(books)]
    rng = random.Random(seed)
    samples = sorted(metric([s for g in rng.choices(groups, k=len(groups)) for s in g]) for _ in range(rounds))
    return samples[int(0.025 * rounds)], samples[int(0.975 * rounds) - 1]


def summary(scores: Sequence[PageScore]) -> dict:
    low, high = interval(scores)
    return {
        "pages": len(scores),
        "books": len({s.book for s in scores}),
        "cer": cer(scores),
        "wer": wer(scores),
        "wer_95": [low, high],
    }


def quantile_plan(kannada_values: Sequence[float], keys: Sequence[str]) -> dict[str, float]:
    """Give the English pages the same spread of a scan measure as the Kannada pages of the same era:
    the i-th of n English pages, in an order fixed by hashing, takes the Kannada value at the same
    quantile. Hashing scatters each book's pages across the spread."""
    values = sorted(kannada_values)
    ordered = sorted(keys, key=lambda k: hashlib.sha256(k.encode()).hexdigest())
    return {key: values[i * len(values) // len(ordered)] for i, key in enumerate(ordered)}


def otsu(gray: np.ndarray) -> int:
    hist = np.bincount(gray.ravel(), minlength=256).astype(float)
    total = hist.sum()
    weights = np.cumsum(hist)
    means = np.cumsum(hist * np.arange(256))
    between = (means[-1] * weights - means * total) ** 2 / np.maximum(weights * (total - weights), 1)
    return int(np.argmax(between))


def line_pitch(gray: np.ndarray) -> float:
    """Pixels between text lines, as kannada-ocr-benchmark's scan.py measures it: the period of the
    row ink profile in the middle half of the page, inside a 5% margin."""
    h, w = gray.shape
    gray = gray[h // 20 : h - h // 20, w // 20 : w - w // 20]
    ink = (gray <= otsu(gray)).astype(float)
    rows = ink[:, ink.shape[1] // 4 : 3 * ink.shape[1] // 4].mean(axis=1)
    rows = rows - rows.mean()
    if not rows.any():
        return 0.0
    corr = np.correlate(rows, rows, mode="full")[len(rows) - 1 :]
    corr = corr[: min(len(corr), 300)]
    rising = np.flatnonzero(np.diff(corr) > 0)
    if not rising.size:
        return 0.0
    trough = int(rising[0])
    return float(trough + np.argmax(corr[trough:]))
