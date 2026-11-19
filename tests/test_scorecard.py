# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import pytest

from kannada_readiness.scorecard import build


def test_quarter_must_look_like_a_quarter():
    with pytest.raises(ValueError):
        build(None, "2026-4", 0)
