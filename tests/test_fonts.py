# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

from kannada_readiness.tasks.fonts import face_id, failing_faces, modern, upright_faces


def test_face_ids_match_fontqa():
    assert face_id("anek-kannada", "AnekKannada[wdth,wght].ttf") == "anek-kannada--anekkannada-wdth-wght"


def test_italics_are_not_upright_faces():
    assert upright_faces("tiro", ["TiroKannada-Italic.ttf", "TiroKannada-Regular.ttf"]) == ["tiro--tirokannada-regular"]


def test_rare_letters_and_old_groups_are_not_modern():
    assert modern({"group": "syllable", "codepoints": "U+0C95 U+0CBE"})
    assert not modern({"group": "syllable", "codepoints": "U+0CDE U+0CBE"})
    assert not modern({"group": "old_cluster", "codepoints": "U+0C95"})


def test_collisions_alone_do_not_fail_a_face():
    rows = [
        {"face_id": "a", "case_id": "c1", "failures": "collision"},
        {"face_id": "b", "case_id": "c1", "failures": "collision no_conjunct"},
        {"face_id": "c", "case_id": "c2", "failures": "missing_glyph"},
    ]
    assert failing_faces(rows, {"c1"}) == {"b": 1}
