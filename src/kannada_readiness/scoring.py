# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Scores from 0 to 100, where 100 means the task is as easy in Kannada as in English.

Every task reduces to 1 of 3 comparisons, so a score always reads the same way:
"Kannada gets X% of what English gets" or "Kannada needs N times what English needs".
"""

from __future__ import annotations

from dataclasses import dataclass


def from_shares(kannada: float, english: float) -> float:
    """Success rates: Kannada's share of English's. 7% against 70% scores 10."""
    if english <= 0:
        raise ValueError("the English share must be positive")
    return _clamp(100 * kannada / english)


def from_errors(kannada: float, english: float) -> float:
    """Error rates: English's errors as a share of Kannada's. 30% against 3% scores 10."""
    if kannada <= 0:
        return 100.0
    return _clamp(100 * english / kannada)


def from_cost(ratio: float) -> float:
    """A cost ratio, Kannada over English. Twice the cost scores 50."""
    if ratio <= 0:
        raise ValueError("the cost ratio must be positive")
    return _clamp(100 / ratio)


def _clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


@dataclass(frozen=True)
class Band:
    """A score range and its colors: 1 teal hue, darker for higher scores in light mode and lighter in
    dark mode. Checked with the dataviz ordinal validator against both page surfaces."""

    low: int
    label: str
    light: str
    dark: str


BANDS = (
    Band(0, "Far behind", "#40c1bd", "#005a58"),
    Band(25, "Behind", "#00a5a1", "#007976"),
    Band(50, "Partway", "#008784", "#0a9a96"),
    Band(75, "Close", "#006a68", "#37bab6"),
    Band(95, "At parity", "#004e4d", "#6dd9d5"),
)


def band(score: int) -> Band:
    return next(b for b in reversed(BANDS) if score >= b.low)
