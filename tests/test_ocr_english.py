# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

from kannada_readiness.measure.ocr_english import eligible, index_fields, parse_page, year_of


def test_index_year():
    fields = index_fields("{{:MediaWiki:Proofreadpage_index_template\n|Language=en\n|Year=c. 1926\n}}")
    assert fields["Language"] == "en"
    assert year_of(fields) == 1926


def test_parse_page_reads_text_image_and_quality():
    body = (
        '"wgRevisionId":42,"prpPageQuality":4 <div class="pagetext"><p>Hello</p><p>world</p></div>'
        '<div class="prp-page-image"><span><img src="//upload.example/p1.jpg?x=1" width="1024" height="1600">'
        "</span></div>"
    )
    page = parse_page("Page:X.djvu/1", body)
    assert (page.revision, page.quality, page.text, page.image_url, page.image_width) == (
        42,
        4,
        "Hello\nworld",
        "https://upload.example/p1.jpg",
        1024,
    )


def book(**fields):
    return {"language": "en", "type": "book", "title": "Index:A Book.djvu"} | fields


def test_only_long_english_printed_books_are_eligible():
    assert eligible(book(), 120)
    assert not eligible(book(), 12)
    assert not eligible(book(type="collection"), 120)
    assert not eligible(book(language="fr"), 120)
    assert not eligible(book(title="Index:United States v. Trump superseding indictment.pdf"), 120)


def test_pages_the_pitch_match_shrank_too_far_are_left_out():
    from kannada_readiness.measure.ocr_english import kept

    assert kept({"title": "a"})
    assert kept({"line_pitch": 40, "target_pitch": 20})
    assert not kept({"line_pitch": 60, "target_pitch": 20})
    assert kept({"line_pitch": 15, "target_pitch": 20})
