# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Type a letter on a laptop and on a phone."""

from __future__ import annotations

from ..claims import tally
from ..context import Context
from ..result import Side, TaskResult
from ..scoring import from_shares
from . import documented


def kgp_phrase(names: list[str], platforms: int) -> str:
    """none ships, only Ubuntu ships, Ubuntu and Windows ship, all ship."""
    if not names:
        return "none ships"
    if len(names) == platforms:
        return "all ship"
    verb = "ships" if len(names) == 1 else "ship"
    return f"{'only ' if len(names) == 1 else ''}{documented.listed(names)} {verb}"


def evaluate(ctx: Context) -> TaskResult:
    keyboard, kgp = tally(ctx.claims, "keyboard"), tally(ctx.claims, "keyboard_kgp")
    with_kgp = [c.name for c in documented.rows(ctx, "keyboard_kgp") if documented.yes(c)]
    kn = (keyboard.kannada_share + kgp.kannada_share) / 2
    en = (keyboard.english_share + kgp.english_share) / 2
    return TaskResult(
        id="typing",
        title="Type a letter on a laptop and a phone",
        question="Is a Kannada keyboard built in, and is it the KGP layout that Karnataka's typists learn?",
        score=from_shares(kn, en),
        kannada=Side(round(kn, 4), f"{keyboard.kannada:g} of {keyboard.platforms} built in, {kgp.kannada:g} with KGP"),
        english=Side(round(en, 4), f"{keyboard.english:g} of {keyboard.platforms} built in, all with QWERTY"),
        line=f"{documented.count(keyboard.kannada, keyboard.platforms).capitalize()} platforms have a Kannada keyboard "
        f"built in; {kgp_phrase(with_kgp, kgp.platforms)} the KGP (Nudi) layout.",
        basis="documented",
        method="6 platforms: Windows 11, macOS, ChromeOS, Ubuntu, Android with Gboard, iOS. Half the score for any "
        "built-in Kannada keyboard, half for the KGP layout, the standard taught for Nudi.",
        sources=documented.sources(ctx, "keyboard") + documented.sources(ctx, "keyboard_kgp"),
        notes=[
            "Half the score rests on the KGP layout: Karnataka's government offices type on it with Nudi. "
            "Phones ship InScript and phonetic layouts instead.",
            "Typing speed with each layout is not measured yet. Method: keystrokes per sentence on the same "
            "parallel text, Kannada InScript and phonetic against English QWERTY.",
        ],
        details={
            "keyboard": documented.breakdown(ctx, "keyboard"),
            "kgp": documented.breakdown(ctx, "keyboard_kgp"),
        },
    )
