# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import shutil

import pytest

from kannada_readiness.hunspell import accepted

pytestmark = pytest.mark.skipif(shutil.which("hunspell") is None, reason="needs the hunspell command")


def test_answers_map_back_to_each_word(tmp_path):
    (tmp_path / "t.aff").write_text("SET UTF-8\nSFX S Y 1\nSFX S 0 s .\n")
    (tmp_path / "t.dic").write_text("2\nhouse/S\nಮನೆ\n")
    assert accepted(tmp_path / "t", ["house", "houses", "hosue", "ಮನೆ", "ಮನ"]) == [True, True, False, True, False]


def test_words_with_spaces_are_refused(tmp_path):
    with pytest.raises(ValueError):
        accepted(tmp_path / "t", ["two words"])


def test_a_word_split_at_zwnj_needs_every_part_accepted(tmp_path):
    (tmp_path / "t.aff").write_text("SET UTF-8\n")
    (tmp_path / "t.dic").write_text("1\nಬರಿ\n")
    assert accepted(tmp_path / "t", ["ಫಿನ್ಸ್\u200cಬರಿ", "ಬರಿ"]) == [False, True]
