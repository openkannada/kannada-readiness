# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The Kannada side of the OCR tasks: kannada-ocr-benchmark's gold pages, read again at 1280 pixels.

The benchmark read most modern pages from 500-pixel thumbnails (its `image_width` is the width
Wikisource displays, not the scan's). Wikimedia serves every page at 1280 pixels, the width the
English control is read at, so both languages are read here at the same requested width.
"""

from __future__ import annotations

import io
import json
import re
import subprocess
from pathlib import Path

from PIL import Image

from ..http import Client
from .ocr_text import score_page, summary

GOLD = "gold/pages.jsonl"
PREDICTIONS = "results/predictions/{system}.jsonl"
WIDTH = 1280
THUMB_WIDTH = re.compile(r"/page(\d+)-\d+px-")


def gold_pages(text: str) -> list[dict]:
    """Validated pages of the benchmark's modern and old subsets, with the benchmark's own page caps
    per book. Its degraded subset is left out, as faded and speckled scans."""
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    return [r for r in rows if r["quality"] == "validated" and r["subset"] in ("modern", "old")]


def full_width(url: str, width: int = WIDTH) -> str:
    """The same page thumbnail at `width` pixels."""
    if not THUMB_WIDTH.search(url):
        raise ValueError(f"not a page thumbnail URL: {url}")
    return THUMB_WIDTH.sub(rf"/page\1-{width}px-", url)


def run(client: Client, pages: list[dict], tessdata: Path, model: str, images: Path, out: Path) -> None:
    """Tesseract with `model` (oem 1, psm 3, its defaults) on every page at 1280 pixels."""
    images.mkdir(parents=True, exist_ok=True)
    results = []
    for page in pages:
        path = images / f"{page['id']}-{WIDTH}.png"
        if not path.exists():
            Image.open(io.BytesIO(client.get(full_width(page["image_url"])))).convert("L").save(path)
        text = subprocess.run(
            [
                *("tesseract", str(path), "stdout", "--tessdata-dir", str(tessdata)),
                *("-l", model, "--oem", "1", "--psm", "3"),
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        results.append({"id": page["id"], "width": Image.open(path).width, "text": text})
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8")


def scores(pages: list[dict], outputs_text: str) -> dict[str, dict]:
    """Error rates per subset for 1 set of outputs (JSONL with `id` and `text`)."""
    outputs = {r["id"]: r["text"] for r in map(json.loads, outputs_text.splitlines()) if r}
    return {
        name: summary([score_page(p["book"], p["text"], outputs[p["id"]]) for p in pages if p["subset"] == name])
        for name in ("modern", "old")
    }
