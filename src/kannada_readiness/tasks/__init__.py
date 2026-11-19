# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The 12 tasks, in the order the scorecard shows them."""

from __future__ import annotations

from collections.abc import Callable

from ..context import Context
from ..result import TaskResult
from . import (
    ai_cost,
    dictation,
    fonts,
    gov_pdf_search,
    legacy_files,
    localization,
    ocr,
    screen_reader,
    spell_check,
    translation,
    typing,
)

TASKS: tuple[tuple[str, Callable[[Context], TaskResult]], ...] = (
    ("typing", typing.evaluate),
    ("spell-check", spell_check.evaluate),
    ("fonts", fonts.evaluate),
    ("legacy-files", legacy_files.evaluate),
    ("gov-pdf-search", gov_pdf_search.evaluate),
    ("ocr-print", ocr.evaluate_print),
    ("ocr-old-book", ocr.evaluate_old),
    ("apps-in-kannada", localization.evaluate),
    ("screen-reader", screen_reader.evaluate),
    ("dictation", dictation.evaluate),
    ("translation", translation.evaluate),
    ("ai-cost", ai_cost.evaluate),
)
