# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""What every task reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

from .scoring import band

Basis = Literal["measured", "documented"]


@dataclass(frozen=True)
class Side:
    """1 language's figure: a number for machines and a short phrase for people."""

    value: float
    text: str


@dataclass(frozen=True)
class Source:
    label: str
    url: str
    ref: str = ""


@dataclass
class TaskResult:
    id: str
    title: str
    question: str
    score: float
    kannada: Side
    english: Side
    line: str
    basis: Basis
    method: str
    sources: list[Source]
    notes: list[str] = field(default_factory=list)
    with_open_kannada: str = ""
    details: dict = field(default_factory=dict)

    def to_json(self, order: int) -> dict:
        rounded = round(self.score)
        b = band(rounded)
        data = asdict(self)
        data.update(order=order, score=rounded, score_exact=round(self.score, 2), band=b.label)
        return data
