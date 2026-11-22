# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Both OCR runs must ask Wikimedia for every page at 1280 pixels, whatever width the record names."""

import io
import json
from types import SimpleNamespace

from PIL import Image

from kannada_readiness.measure import ocr_english, ocr_kannada

URL = "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a9/B.pdf/page26-500px-B.pdf.jpg"


class Scans:
    def __init__(self):
        self.urls = []

    def get(self, url):
        self.urls.append(url)
        image = io.BytesIO()
        Image.new("L", (40, 60), 255).save(image, format="PNG")
        return image.getvalue()


def no_tesseract(monkeypatch, module):
    monkeypatch.setattr(module.subprocess, "run", lambda *a, **k: SimpleNamespace(stdout="text"))


def test_english_pages_are_requested_at_1280_pixels(tmp_path, monkeypatch):
    no_tesseract(monkeypatch, ocr_english)
    pages = tmp_path / "pages.jsonl"
    pages.write_text(json.dumps({"title": "Page:B.pdf/26", "image_url": URL}) + "\n")
    scans = Scans()
    ocr_english.run(scans, pages, tmp_path, tmp_path / "images", tmp_path / "out.jsonl")
    assert scans.urls == [URL.replace("-500px-", "-1280px-")]


def test_kannada_pages_are_requested_at_1280_pixels(tmp_path, monkeypatch):
    no_tesseract(monkeypatch, ocr_kannada)
    scans = Scans()
    ocr_kannada.run(
        scans, [{"id": "a", "image_url": URL}], tmp_path, "kan", tmp_path / "images", tmp_path / "out.jsonl"
    )
    assert scans.urls == [URL.replace("-500px-", "-1280px-")]
