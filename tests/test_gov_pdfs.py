# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import csv

from kannada_readiness.measure.gov_pdfs import classify, damage, kannada_counts


def test_clean_english_has_no_damage():
    assert damage("The Deputy Commissioner shall publish the list of beneficiaries in a newspaper.") == 0


def test_spaced_out_letters_count_as_damage():
    assert damage("G o v e r n m e n t order") > 0.15


def test_words_run_together_and_unmapped_glyphs_count_as_damage():
    assert damage("thedeputycommissionershallpublishthelist (cid:12) ok") == 2 / 3


def test_a_and_i_are_words_not_damage():
    assert damage("I saw a dog") == 0


def test_kannada_counts_only_clean_unicode_as_searchable(tmp_path):
    path = tmp_path / "audit.csv"
    rows = [("unicode", "no"), ("unicode", "yes"), ("mixed", "no"), ("legacy", ""), ("scanned", ""), ("no-kannada", "")]
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class", "unicode_text_layer_damaged"])
        w.writerows(rows)
    assert kannada_counts(path) == {"pdfs": 6, "with_text": 4, "legacy_or_mixed": 2, "clean": 1}


def test_text_layers_are_classified_from_their_measures():
    def rec(letters, broken, dictionary):
        return {"latin_letters": letters, "damage": broken, "dictionary_share": dictionary}

    assert classify(rec(100, 0.0, 0.9)) == "no-text"
    assert classify(rec(5000, 0.0, 0.05)) == "unreadable"
    assert classify(rec(5000, 0.02, 0.9)) == "clean"
    assert classify(rec(5000, 0.3, 0.9)) == "broken"
    assert classify(rec(5000, 0.02, 0.5)) == "broken"


def test_unmapped_glyphs_count_as_damage():
    assert damage("word \ue001\ue002 other \ufffd") == 2 / 4
