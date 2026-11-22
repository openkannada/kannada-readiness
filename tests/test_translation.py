# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

from types import SimpleNamespace

import pytest

from kannada_readiness.claims import Claim
from kannada_readiness.tasks import translation


def fake_context(microsoft_has_kannada: bool, claimed: str):
    answers = {
        translation.MICROSOFT: {"translation": {"kn": {}} if microsoft_has_kannada else {}},
        translation.FIREFOX: {"data": [{"fromLang": "en", "toLang": "kn", "fileType": "model"}]},
    }
    claims = [
        Claim("translation", "Microsoft Translator", claimed, "yes", "https://x", "q", "2026-11-19"),
        Claim("translation", "Firefox built-in translation", "no", "yes", "https://x", "q", "2026-11-19"),
    ]
    return SimpleNamespace(live_json=answers.__getitem__, claims=claims)


def test_firefox_needs_both_directions():
    assert translation.live_checks(fake_context(True, "yes"))["Firefox built-in translation"] is False


def test_a_claim_the_live_api_contradicts_stops_the_run():
    with pytest.raises(ValueError, match="Microsoft Translator"):
        translation.evaluate(fake_context(False, "yes"))
