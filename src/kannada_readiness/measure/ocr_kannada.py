# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The Kannada side of the OCR tasks, from kannada-ocr-benchmark's gold pages and saved outputs.
The benchmark's `image_width` is the width Wikisource displays, not the width of the scan Tesseract
read: most modern scans are 500 pixels wide. `widths` measures the real scans.
"""

from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path

from PIL import Image

from ..http import Client
from .ocr_text import era, score_page, summary

GOLD = "gold/pages.jsonl"
PREDICTIONS = "results/predictions/{system}.jsonl"


def gold_pages(text: str) -> list[dict]:
    """Validated pages of modern or old print. The benchmark's degraded subset goes back to its
    era, since the English control has no such filter."""
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    return [dict(r, era=era(r["year"])) for r in rows if r["quality"] == "validated" and era(r["year"])]


def widths(pages: list[dict], client: Client, local_images: Path | None) -> dict[str, int]:
    """Pixel width of each scan Tesseract read, from a local copy found by its SHA-256, else downloaded."""
    local: dict[str, Path] = {}
    if local_images and local_images.is_dir():
        local = {hashlib.sha256(p.read_bytes()).hexdigest(): p for p in local_images.iterdir() if p.is_file()}
    result = {}
    for page in pages:
        path = local.get(page["image_sha256"])
        data = path.read_bytes() if path else client.get(page["image_url"])
        if hashlib.sha256(data).hexdigest() != page["image_sha256"]:
            raise ValueError(f"scan of page {page['id']} does not match its SHA-256")
        result[page["id"]] = Image.open(io.BytesIO(data)).width
    return result


def line_pitches(pages: list[dict]) -> dict[str, list[float]]:
    """Line pitch of the scans Tesseract read, per era, as the benchmark measured them."""
    return {name: [p["scan_quality"]["line_pitch"] for p in pages if p["era"] == name] for name in ("modern", "old")}


def scores(pages: list[dict], outputs_text: str) -> dict[str, dict]:
    """Error rates per era for 1 system's saved outputs."""
    outputs = {r["id"]: r["text"] for r in map(json.loads, outputs_text.splitlines()) if r}
    return {
        name: summary([score_page(p["book"], p["text"], outputs[p["id"]]) for p in pages if p["era"] == name])
        for name in ("modern", "old")
    }
