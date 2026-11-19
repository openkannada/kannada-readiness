# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""An English control for the Kannada OCR benchmark: the same kind of pages, engine and scoring.

kannada-ocr-benchmark scores Tesseract on validated Kannada Wikisource pages, split into modern
print (1950 and later) and old print (1848 to 1948). This module builds the same split from
validated English Wikisource books, shrinks the scans to the same spread of line pitch (pixels
between text lines) as the Kannada scans of the same era so neither language gets sharper text, runs Tesseract's English model in the
same page mode, and scores both languages with the same normalization (measure/ocr_text.py).
"""

from __future__ import annotations

import html
import json
import random
import re
import subprocess
import urllib.error
import urllib.parse
from dataclasses import dataclass
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from ..http import Client
from .ocr_text import era, line_pitch, score_page, summary

SITE = "https://en.wikisource.org"
API = f"{SITE}/w/api.php"
CATEGORY = "Category:Index Validated"
SEED = 2026
BOOKS = {"modern": 10, "old": 20}
PAGES_PER_BOOK = {"modern": 4, "old": 3}
MIN_LETTERS = 400
# Printed books run long; born-digital acts, court orders and letters, which OCR far more easily, do not.
MIN_PAGES = 60
# Born-digital court documents that pass the page-count rule; they are not printed books.
EXCLUDED_BOOKS = frozenset(
    {
        "United States v. Trump superseding indictment.pdf",
        "For Women Scotland Ltd v The Scottish Ministers (2025, UKSC).pdf",
    }
)


def index_fields(wikitext: str) -> dict[str, str]:
    """The |Key=value fields of a ProofreadPage index, first line of each value only."""
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^\|(\w+)=(.*)$", wikitext, re.M)}


def year_of(fields: dict[str, str]) -> int | None:
    found = re.search(r"\b(1[5-9]\d\d|20[0-2]\d)\b", fields.get("Year", ""))
    return int(found.group(1)) if found else None


class _Text(HTMLParser):
    BLOCK = frozenset({"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "center"})
    SKIP = ("reference", "mw-cite-backlink", "mw-editsection", "noprint")
    VOID = frozenset({"br", "hr", "img", "meta", "link", "input", "wbr", "col", "source"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[bool] = []
        self.tables = self.images = 0

    def handle_starttag(self, tag, attrs):
        self.tables += tag == "table"
        self.images += tag == "img"
        if tag in self.BLOCK:
            self.parts.append("\n")
        if tag in self.VOID:
            return
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()
        style = (attributes.get("style") or "").replace(" ", "")
        self.stack.append(tag in ("style", "script") or any(c in classes for c in self.SKIP) or "display:none" in style)

    def handle_endtag(self, tag):
        if tag not in self.VOID and self.stack:
            self.stack.pop()
        if tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not any(self.stack):
            self.parts.append(data)


@dataclass(frozen=True)
class Page:
    title: str
    revision: int
    quality: int
    text: str
    image_url: str
    image_width: int
    tables: int
    images: int


def parse_page(title: str, body: str) -> Page | None:
    """Text, revision, quality and scan of a rendered Page view, as kannada-ocr-benchmark reads it."""
    start, end = body.find('class="pagetext"'), body.find('class="prp-page-image"')
    image = re.search(r'class="prp-page-image"><span><img src="([^"]+)"[^>]*?width="(\d+)"', body)
    revision = re.search(r'"wgRevisionId":(\d+)', body)
    quality = re.search(r'"prpPageQuality":(\d)', body)
    if start < 0 or not image or not revision or not quality:
        return None
    parser = _Text()
    parser.feed(body[body.rfind("<", 0, start) : end if end > start else None])
    text = re.sub(r"[ \t]+", " ", "".join(parser.parts))
    text = re.sub(r"\n\s*\n+", "\n", text).strip()
    url = html.unescape(image.group(1)).split("?", 1)[0]
    return Page(
        title=title,
        revision=int(revision.group(1)),
        quality=int(quality.group(1)),
        text=text,
        image_url="https:" + url if url.startswith("//") else url,
        image_width=int(image.group(2)),
        tables=parser.tables,
        images=parser.images,
    )


def usable(page: Page) -> bool:
    letters = sum(c.isascii() and c.isalpha() for c in page.text)
    return page.quality == 4 and page.tables == 0 and page.images == 0 and letters >= MIN_LETTERS


def _api(client: Client, **params: str) -> dict:
    return client.get_json(f"{API}?{urllib.parse.urlencode({'format': 'json', **params})}")


def list_indexes(client: Client) -> list[str]:
    titles, more = [], {}
    while True:
        data = _api(
            client,
            action="query",
            list="categorymembers",
            cmtitle=CATEGORY,
            cmnamespace="106",
            cmlimit="500",
            **more,
        )
        titles += [m["title"] for m in data["query"]["categorymembers"]]
        if "continue" not in data:
            return titles
        more = {"cmcontinue": data["continue"]["cmcontinue"]}


def index_records(client: Client, titles: list[str]) -> list[dict]:
    records = []
    for i in range(0, len(titles), 50):
        data = _api(
            client,
            action="query",
            prop="revisions",
            rvprop="content",
            rvslots="main",
            titles="|".join(titles[i : i + 50]),
        )
        for page in data["query"]["pages"].values():
            content = page.get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("*", "")
            fields = index_fields(content)
            records.append(
                {
                    "title": page["title"],
                    "language": fields.get("Language", ""),
                    "type": fields.get("Type", ""),
                    "year": year_of(fields),
                }
            )
    return records


def eligible(record: dict, pages: int) -> bool:
    """English works of type book with 60 or more scanned pages."""
    return (
        record["language"] in ("", "en")
        and record["type"] == "book"
        and pages >= MIN_PAGES
        and record["title"].removeprefix("Index:") not in EXCLUDED_BOOKS
    )


def page_counts(client: Client, files: list[str]) -> dict[str, int]:
    """Scanned pages of each file, 50 files per request."""
    counts: dict[str, int] = {}
    for i in range(0, len(files), 50):
        titles = "|".join(f"File:{f}" for f in files[i : i + 50])
        data = _api(client, action="query", prop="imageinfo", iiprop="size", titles=titles)
        names = {n["to"]: n["from"] for n in data["query"].get("normalized", [])}
        for page in data["query"]["pages"].values():
            info = page.get("imageinfo", [{}])[0]
            title = names.get(page["title"], page["title"])
            counts[title.removeprefix("File:")] = int(info.get("pagecount", 0))
    return counts


def spread(count: int, wanted: int, rng: random.Random) -> list[int]:
    """Candidate page numbers from the body of a book, skipping the first and last 10%."""
    first, last = max(1, count // 10), max(1, count - count // 10)
    numbers = list(range(first, last + 1))
    rng.shuffle(numbers)
    return numbers[: wanted * 4]


def choose_pages(client: Client, file: str, count: int, wanted: int, rng: random.Random) -> list[Page]:
    """Up to `wanted` usable validated pages from 1 book, trying candidates spread through it."""
    chosen: list[Page] = []
    for number in spread(count, wanted, rng):
        title = f"Page:{file}/{number}"
        try:
            body = client.get_text(f"{SITE}/wiki/{urllib.parse.quote(title.replace(' ', '_'))}")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                continue
            raise
        page = parse_page(title, body)
        if page and usable(page):
            chosen.append(page)
        if len(chosen) == wanted:
            break
    return chosen


def collect(client: Client, out: Path) -> None:
    """Writes the control pages to `out` (JSONL): 1 line per page with its reference text."""
    rng = random.Random(SEED)
    titles = list_indexes(client)
    rng.shuffle(titles)
    books = {name: 0 for name in BOOKS}
    pages: list[dict] = []
    for start in range(0, len(titles), 50):
        if all(books[s] >= BOOKS[s] for s in BOOKS):
            break
        records = index_records(client, titles[start : start + 50])
        wanted = [
            r
            for r in records
            if r["language"] in ("", "en")
            and r["year"]
            and (subset := era(r["year"]))
            and books[subset] < BOOKS[subset]
        ]
        counts = page_counts(client, [r["title"].removeprefix("Index:") for r in wanted])
        for record in wanted:
            subset = era(record["year"])
            file = record["title"].removeprefix("Index:")
            count = counts.get(file, 0)
            if books[subset] >= BOOKS[subset] or not eligible(record, count):
                continue
            chosen = choose_pages(client, file, count, PAGES_PER_BOOK[subset], rng)
            if len(chosen) < 2:
                continue
            books[subset] += 1
            for page in chosen:
                pages.append(
                    {
                        "subset": subset,
                        "book": file,
                        "year": record["year"],
                        "title": page.title,
                        "revision": page.revision,
                        "image_url": page.image_url,
                        "image_width": page.image_width,
                        "text": page.text,
                    }
                )
    out.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in pages), encoding="utf-8")


def run(
    client: Client, pages: Path, tessdata: Path, images: Path, out: Path, pitches: dict[str, float] | None = None
) -> None:
    """Tesseract's English model (oem 1, psm 3, its defaults) on every control page, at the
    resolution Wikisource serves. With `pitches`, each scan is first shrunk until its line pitch
    matches its planned Kannada line pitch; a scan already coarser is left as it is."""
    images.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for line in pages.read_text(encoding="utf-8").splitlines()]
    results = []
    for row in rows:
        scan = Image.open(BytesIO(client.get(row["image_url"]))).convert("L")
        record = {"title": row["title"]}
        if pitches is not None:
            pitch, target = line_pitch(np.asarray(scan)), pitches[row["title"]]
            record |= {"line_pitch": pitch, "target_pitch": target}
            if pitch > target > 0:
                scan = scan.resize(
                    (round(scan.width * target / pitch), round(scan.height * target / pitch)), Image.LANCZOS
                )
        path = images / f"{re.sub(r'\W+', '_', row['title'])[:140]}-{scan.width}.png"
        scan.save(path)
        record["width"] = scan.width
        record["output"] = subprocess.run(
            [
                *("tesseract", str(path), "stdout", "--tessdata-dir", str(tessdata)),
                *("-l", "eng", "--oem", "1", "--psm", "3"),
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        results.append(record)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8")


# A page the line-pitch match shrank below this share of its size was mostly mismeasured: the
# autocorrelation locked onto twice the real line spacing.
MIN_SHRINK = 0.4


def kept(record: dict) -> bool:
    pitch, target = record.get("line_pitch", 0), record.get("target_pitch", 0)
    return not (pitch > target > 0 and target / pitch < MIN_SHRINK)


def scores(pages: Path, outputs: Path) -> dict[str, dict]:
    """Error rates per era, scored as the Kannada side is."""
    records = [json.loads(line) for line in outputs.read_text(encoding="utf-8").splitlines()]
    hyp = {r["title"]: r["output"] for r in records if kept(r)}
    rows = [json.loads(line) for line in pages.read_text(encoding="utf-8").splitlines()]
    return {
        name: summary(
            [
                score_page(r["book"], r["text"], hyp[r["title"]])
                for r in rows
                if r["subset"] == name and r["title"] in hyp
            ]
        )
        for name in ("modern", "old")
    }
