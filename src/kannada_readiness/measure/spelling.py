# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""False alarms of the spell checkers people get, on the same professionally translated text.

Both sides of WMT24++ en-kn_IN are correct, edited text, so every word a dictionary rejects is a
false alarm the writer has to look at. Both dictionaries come from LibreOffice's dictionaries
repository at 1 commit: en_US, and kn_IN, which the repository has carried since May 2025.
Open Kannada's own kn_IN, not yet shipped anywhere, is measured on the same words for comparison.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from ..hunspell import accepted

ENGLISH_WORD = re.compile(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*")
KANNADA_WORD = re.compile(r"[\u0c80-\u0ce5\u0cf1-\u0cff\u200c\u200d]+")


def segments(wmt_jsonl: Path) -> list[tuple[str, str]]:
    """(English, Kannada) pairs, without the segments the dataset flags as bad."""
    rows = (json.loads(line) for line in wmt_jsonl.read_text(encoding="utf-8").splitlines() if line.strip())
    return [(r["source"], r["target"]) for r in rows if not r["is_bad_source"]]


def _chunks_without_digits(text: str) -> list[str]:
    """Whitespace chunks with no digit in them: a number with a case ending, such as
    2019ರಲ್ಲಿ or 1990s, is not a dictionary word in either language."""
    return [c for c in text.split() if not any(ch.isdigit() for ch in c)]


def english_words(text: str) -> list[str]:
    return [w.replace("\u2019", "'") for c in _chunks_without_digits(text) for w in ENGLISH_WORD.findall(c)]


def kannada_words(text: str) -> list[str]:
    chunks = _chunks_without_digits(unicodedata.normalize("NFC", text))
    words = (w.strip("\u200c\u200d") for c in chunks for w in KANNADA_WORD.findall(c))
    return [w for w in words if w]


def false_alarms(dictionary: Path, words: list[str]) -> dict:
    """Rejected share of word tokens, and the most frequent rejected words."""
    types = sorted(set(words))
    verdict = dict(zip(types, accepted(dictionary, types), strict=True))
    rejected = Counter(w for w in words if not verdict[w])
    return {
        "tokens": len(words),
        "types": len(types),
        "rejected_tokens": sum(rejected.values()),
        "rejected_share": sum(rejected.values()) / len(words),
        "top_rejected": [w for w, _ in rejected.most_common(15)],
    }


def measure(wmt_jsonl: Path, kannada: Path, english: Path, open_kannada: Path) -> dict:
    pairs = segments(wmt_jsonl)
    kannada_text = [w for _, kn in pairs for w in kannada_words(kn)]
    return {
        "segments": len(pairs),
        "english": false_alarms(english, [w for en, _ in pairs for w in english_words(en)]),
        "kannada": false_alarms(kannada, kannada_text),
        "kannada_open_kannada": false_alarms(open_kannada, kannada_text),
    }
