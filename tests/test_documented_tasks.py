# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Every documented task must still run, and read correctly, when all or none of its platforms
support Kannada."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from kannada_readiness.claims import Claim
from kannada_readiness.tasks import dictation, legacy_files, screen_reader, translation, typing

ROOT = Path(__file__).resolve().parents[1]
LIVE = {
    dictation.COMMON_VOICE: [
        {
            "locale": "kn",
            "is_contributable": 0,
            "localizedPercentage": 12,
            "sentencesCount": {"currentCount": 55, "targetSentenceCount": 5000},
        }
    ],
}


def context(answer: str):
    platforms = {
        "keyboard": ["A", "B"],
        "keyboard_kgp": ["A", "B"],
        "legacy_files": ["A", "B"],
        "screen_reader": ["A", "B"],
        "dictation": ["A", "B"],
        "translation": ["Microsoft Translator", "Firefox built-in translation", "C"],
    }
    claims = [
        Claim(cap, name, answer, "yes", "https://x", "q", "2026-11-19")
        for cap, names in platforms.items()
        for name in names
    ]
    have = answer == "yes"
    live = dict(LIVE)
    live[translation.MICROSOFT] = {"translation": {"kn": {}} if have else {}}
    live[translation.FIREFOX] = {
        "data": [{"fromLang": a, "toLang": b, "fileType": "model"} for a, b in (("en", "kn"), ("kn", "en"))]
        if have
        else []
    }
    return SimpleNamespace(claims=claims, live_json=live.__getitem__, data=lambda *p: ROOT.joinpath("data", *p))


@pytest.mark.parametrize("module", [typing, legacy_files, screen_reader, dictation, translation])
@pytest.mark.parametrize(("answer", "score"), [("yes", 100), ("no", 0)])
def test_documented_tasks_handle_all_and_none(module, answer, score):
    result = module.evaluate(context(answer))
    assert round(result.score) == score
    assert "  " not in result.line and not result.line.endswith(";.")
    assert ("none" in result.line.lower()) == (answer == "no")


def test_kgp_phrase():
    assert typing.kgp_phrase([], 6) == "none ships"
    assert typing.kgp_phrase(["Ubuntu"], 6) == "only Ubuntu ships"
    assert typing.kgp_phrase(["Ubuntu", "Windows"], 6) == "Ubuntu and Windows ship"
    assert typing.kgp_phrase(["a", "b"], 2) == "all ship"
