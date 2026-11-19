# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Ask the `hunspell` command which words a dictionary accepts."""

from __future__ import annotations

import subprocess
from pathlib import Path


def accepted(dictionary: Path, words: list[str]) -> list[bool]:
    """Whether `dictionary` (a path without .dic or .aff) accepts each word, in order.

    Pipe mode answers each input line with 1 line per word and then a blank line, so 1 word per
    line maps every answer back to its word.
    """
    if any(not w or any(c.isspace() for c in w) for w in words):
        raise ValueError("each word must be non-empty and contain no whitespace")
    result = subprocess.run(
        ["hunspell", "-a", "-i", "utf-8", "-d", str(dictionary)],
        input="".join(f"^{w}\n" for w in words),
        capture_output=True,
        text=True,
        check=True,
    )
    blocks = result.stdout.split("\n\n")
    answers = [block.strip().splitlines() for block in blocks[: len(words)]]
    if len(answers) != len(words) or any(len(a) == 0 for a in answers):
        raise RuntimeError("hunspell gave a different number of answers than words")
    return [a[-1][0] in "*+-" for a in answers]
