# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import pytest

from kannada_readiness.scoring import band, from_cost, from_errors, from_shares


def test_shares_compare_kannada_with_english():
    assert from_shares(0.07, 0.70) == pytest.approx(10)
    assert from_shares(0.9, 0.6) == 100


def test_errors_score_english_errors_as_a_share_of_kannada_errors():
    assert from_errors(0.30, 0.03) == pytest.approx(10)
    assert from_errors(0.02, 0.03) == 100
    assert from_errors(0.0, 0.0) == 100


def test_cost_ratio_of_2_scores_50():
    assert from_cost(2.0) == 50
    with pytest.raises(ValueError):
        from_cost(0)


def test_shares_need_a_positive_english_share():
    with pytest.raises(ValueError):
        from_shares(0.5, 0)


@pytest.mark.parametrize(
    ("score", "label"),
    [
        (0, "Far behind"),
        (24, "Far behind"),
        (25, "Behind"),
        (74, "Partway"),
        (75, "Close"),
        (95, "At parity"),
        (100, "At parity"),
    ],
)
def test_bands(score, label):
    assert band(score).label == label


def test_retry_after_uses_the_server_value_then_backs_off():
    from kannada_readiness.http import retry_after

    assert retry_after("20", 0) == 20
    assert retry_after("9999", 0) == 300
    assert [retry_after(None, a) for a in range(3)] == [15, 30, 60]
