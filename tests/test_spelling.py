# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

from kannada_readiness.measure.spelling import english_words, kannada_words


def test_numbers_with_endings_are_not_words():
    assert kannada_words("2019ರಲ್ಲಿ ಮನೆ") == ["ಮನೆ"]
    assert english_words("the 1990s were COVID-19 years") == ["the", "were", "years"]


def test_kannada_words_drop_edge_joiners_and_punctuation():
    assert kannada_words("ಮನೆ‌, ಕರ್ನಾಟಕ.") == ["ಮನೆ", "ಕರ್ನಾಟಕ"]


def test_english_apostrophes_stay_in_the_word():
    assert english_words("don’t stop") == ["don't", "stop"]


def test_an_ending_written_apart_after_a_number_is_not_a_word():
    assert kannada_words("2022 ರಲ್ಲಿ ಮನೆ") == ["ಮನೆ"]
    assert kannada_words("2022 ರ ಮನೆ") == ["ಮನೆ"]
    assert kannada_words("2 ಮನೆ") == ["ಮನೆ"]
