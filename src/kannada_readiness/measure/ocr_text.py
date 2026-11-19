# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""1 normalization and 1 scorer for OCR output in both languages, so neither side is graded more kindly."""

from __future__ import annotations

import random
import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

from rapidfuzz.distance import Levenshtein

NORMALIZATION = "nfc-zw-anusvara-quotes-v1"
ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿­"))
QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"})
ANUSVARA_LOOKALIKE = re.compile(r"(?<=[ಀ-೥])[೦o]")
LINE_END_HYPHEN = re.compile(r"(?<=\S)[-‐‑]\s*\n\s*(?=\S)")
WHITESPACE = re.compile(r"\s+")
WIDTH = 1280
THUMB_WIDTH = re.compile(r"/page(\d+)-\d+px-")


def full_width(url: str, width: int = WIDTH) -> str:
    """The same page thumbnail at `width` pixels."""
    if not THUMB_WIDTH.search(url):
        raise ValueError(f"not a page thumbnail URL: {url}")
    return THUMB_WIDTH.sub(rf"/page\1-{width}px-", url)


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
