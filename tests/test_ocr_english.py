# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import json

from kannada_readiness.measure.ocr_english import (
    index_fields,
    kannada_widths,
    normalize,
    parse_page,
    subset_of,
    year_of,
)


def test_subsets_mirror_the_kannada_benchmark():
    assert subset_of(1950) == "modern"
    assert subset_of(1948) == "old"
    assert subset_of(1949) is None
    assert subset_of(1847) is None


def test_index_year():
    fields = index_fields("{{:MediaWiki:Proofreadpage_index_template\n|Language=en\n|Year=c. 1926\n}}")
    assert fields["Language"] == "en"
    assert year_of(fields) == 1926


def test_normalize_folds_quotes_and_joins_line_end_hyphens():
    assert normalize("“Good” govern-\nment — done") == '"Good" government - done'


def test_parse_page_reads_text_image_and_quality():
    body = (
        '"wgRevisionId":42,"prpPageQuality":4 <div class="pagetext"><p>Hello</p><p>world</p></div>'
        '<div class="prp-page-image"><span><img src="//upload.example/p1.jpg?x=1" width="1024" height="1600"></span></div>'
    )
    page = parse_page("Page:X.djvu/1", body)
    assert (page.revision, page.quality, page.text, page.image_url, page.image_width) == (
        42,
        4,
        "Hello\nworld",
        "https://upload.example/p1.jpg",
        1024,
    )


def test_kannada_widths_are_subset_medians():
    rows = [{"subset": "modern", "image_width": w} for w in (700, 826, 950)] + [{"subset": "old", "image_width": 1280}]
    assert kannada_widths("\n".join(json.dumps(r) for r in rows)) == {"modern": 826, "old": 1280}


def test_only_english_printed_books_are_eligible():
    from kannada_readiness.measure.ocr_english import eligible

    assert eligible({"language": "en", "type": "book"}, 120)
    assert not eligible({"language": "en", "type": "book"}, 12)
    assert not eligible({"language": "en", "type": "collection"}, 120)
    assert not eligible({"language": "fr", "type": "book"}, 120)
