# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Can a government PDF's text be searched? The English control for the Karnataka audit.

The audit (data/gov-pdfs/audit-pdfs.csv) classified 552 PDFs from 50 Karnataka government sites.
For the PDFs with a Kannada text layer it says whether the text comes out as correct Unicode. This
module asks the same question of the PDFs from the same sample whose text layer is English: each is
downloaded, read with `pdftotext`, scored, and deleted.
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

from ..http import USER_AGENT
from ..hunspell import accepted

DAMAGE_LIMIT = 0.15
MIN_LETTERS = 200
MIN_DICTIONARY_SHARE = 0.6
UNREADABLE_BELOW = 0.2
TOKEN = re.compile(r"\S+")
WORD = re.compile(r"[A-Za-z]{3,}")
BROKEN = re.compile(r"\(cid:\d+\)|[-�]")


def kannada_counts(audit_csv: Path) -> dict:
    """PDFs with a Kannada text layer, and those whose Kannada comes out as correct Unicode."""
    rows = list(csv.DictReader(audit_csv.open(encoding="utf-8")))
    with_text = [r for r in rows if r["class"] in ("unicode", "mixed", "legacy")]
    clean = [r for r in with_text if r["class"] == "unicode" and r["unicode_text_layer_damaged"] == "no"]
    legacy = [r for r in with_text if r["class"] in ("legacy", "mixed")]
    return {
        "pdfs": len(rows),
        "with_text": len(with_text),
        "legacy_or_mixed": len(legacy),
        "clean": len(clean),
    }


def english_candidates(audit_csv: Path) -> list[dict]:
    """The audit's PDFs with a text layer but no Kannada text."""
    return [r for r in csv.DictReader(audit_csv.open(encoding="utf-8")) if r["class"] == "no-kannada"]


def damage(text: str) -> float:
    """Share of tokens that show a broken text layer: letters spaced apart, words run together,
    or unmapped glyphs. The English counterpart of the audit's detached-sign measure."""
    tokens = TOKEN.findall(text)
    if not tokens:
        return 1.0
    bad = sum(
        1
        for t in tokens
        if BROKEN.search(t) or (len(t) == 1 and t.isalpha() and t not in "aAI") or (len(t) > 25 and t.isalpha())
    )
    return bad / len(tokens)


def assess(text: str, dictionary: Path) -> dict:
    """The raw measures of 1 text layer; `classify` turns them into a verdict."""
    words = [w.lower() for w in WORD.findall(text)]
    types = sorted(set(words))
    known = dict(zip(types, accepted(dictionary, types), strict=True)) if types else {}
    return {
        "latin_letters": sum(c.isascii() and c.isalpha() for c in text),
        "damage": round(damage(text), 4),
        "dictionary_share": round(sum(known[w] for w in words) / len(words), 4) if words else 0.0,
    }


def classify(record: dict) -> str:
    """no-text: under 200 Latin letters. unreadable: under 20% dictionary words, so the language
    cannot be told; some are Kannada set in Tunga with no Unicode map. clean or broken otherwise."""
    if record["latin_letters"] < MIN_LETTERS:
        return "no-text"
    if record["dictionary_share"] < UNREADABLE_BELOW:
        return "unreadable"
    ok = record["damage"] <= DAMAGE_LIMIT and record["dictionary_share"] >= MIN_DICTIONARY_SHARE
    return "clean" if ok else "broken"


def pdf_text(url: str) -> str:
    with tempfile.TemporaryDirectory() as scratch:
        path = Path(scratch) / "doc.pdf"
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=120) as response:
            path.write_bytes(response.read())
        return subprocess.run(
            ["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True, text=True, check=True
        ).stdout


def measure(audit_csv: Path, dictionary: Path, out: Path) -> None:
    """Appends 1 line per candidate PDF to `out`; candidates already there are skipped."""
    done = {json.loads(line)["url"] for line in out.read_text().splitlines()} if out.exists() else set()
    with out.open("a", encoding="utf-8") as log:
        for row in english_candidates(audit_csv):
            if row["url"] in done:
                continue
            record = {"url": row["url"], "organization": row["organization"]}
            try:
                record |= assess(pdf_text(row["final_url"] or row["url"]), dictionary)
            except Exception as error:
                record |= {"error": f"{type(error).__name__}: {error}"[:200]}
            log.write(json.dumps(record, ensure_ascii=False) + "\n")
            log.flush()
            time.sleep(1.5)


def english_counts(measured: Path) -> dict:
    rows = [json.loads(line) for line in measured.read_text().splitlines()]
    verdicts = [classify(r) for r in rows if "error" not in r]
    return {
        "candidates": len(rows),
        "unreachable": len(rows) - len(verdicts),
        "no_text": verdicts.count("no-text"),
        "unreadable": verdicts.count("unreadable"),
        "with_text": verdicts.count("clean") + verdicts.count("broken"),
        "clean": verdicts.count("clean"),
    }
