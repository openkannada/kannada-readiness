# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import pytest

from kannada_readiness.claims import Claim, _squash, page_text, stale, tally


def claim(platform, kannada, english="yes", capability="dictation"):
    return Claim(capability, platform, kannada, english, "https://example.org", "q", "2026-11-19")


def test_tally_gives_half_credit_for_partial_and_leaves_out_unclear():
    rows = [claim("a", "yes"), claim("b", "partial"), claim("c", "no"), claim("d", "unclear")]
    t = tally(rows, "dictation")
    assert (t.kannada, t.english, t.platforms, t.unclear) == (1.5, 3.0, 3, ("d",))


def test_tally_only_counts_its_capability():
    rows = [claim("a", "yes"), claim("b", "no", capability="ocr")]
    assert tally(rows, "dictation").platforms == 1


def test_unknown_answers_are_rejected():
    with pytest.raises(ValueError):
        claim("a", "maybe")


def test_quotes_match_across_markup_and_case():
    assert _squash("Kannada | `kn` | ✔") in _squash(page_text("<td>KANNADA</td> <td>kn</td> <td>✔</td>"))


class Pages:
    def __init__(self, text):
        self.text, self.fetched = text, []

    def get_text(self, url):
        self.fetched.append(url)
        return self.text


def test_stale_reports_a_missing_quote_and_skips_absence_claims():
    present = Claim("ocr", "a", "yes", "yes", "https://a", "Kannada", "2026-11-19")
    gone = Claim("ocr", "b", "yes", "yes", "https://b", "Telugu", "2026-11-19")
    absent = Claim("ocr", "c", "no", "yes", "https://c", "absent from list", "2026-11-19")
    pages = Pages("<li>Kannada</li>")
    assert [c.platform for c, _ in stale(pages, [present, gone, absent])] == ["b"]
    assert pages.fetched == ["https://a", "https://b"]


def test_lists_read_as_english():
    from kannada_readiness.tasks.documented import do_not, listed

    assert listed(["Windows"]) == "Windows"
    assert listed(["Windows", "macOS", "iOS"]) == "Windows, macOS and iOS"
    assert do_not(["Windows"]) == "Windows does not"
    assert do_not(["DeepL", "Apple"]) == "DeepL and Apple do not"
