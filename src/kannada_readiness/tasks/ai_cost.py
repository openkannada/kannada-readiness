# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Ask an AI model in Kannada, and what it costs."""

from __future__ import annotations

import csv
import io

from ..context import Context
from ..result import Side, Source, TaskResult
from ..scoring import from_cost

SUMMARY = "results/token-tax/summary.csv"
CHATGPT = "o200k"


def evaluate(ctx: Context) -> TaskResult:
    rows = list(csv.DictReader(io.StringIO(ctx.repo_file("llm_bench", SUMMARY).decode("utf-8"))))
    chosen = next(r for r in rows if r["tokenizer"] == CHATGPT)
    ratio = float(chosen["ratio"])
    groups = {min([r["tokenizer"], *r["same_counts_as"].split()]): float(r["ratio"]) for r in rows}
    ratios = sorted(groups.values())
    pin = ctx.pins.repos["llm_bench"]
    return TaskResult(
        id="ai-cost",
        title="Ask an AI model in Kannada",
        question="How many more tokens, and so how much more money and context, does the same message cost in Kannada?",
        score=from_cost(ratio),
        kannada=Side(round(ratio, 4), f"{ratio:.2f} tokens per English token"),
        english=Side(1.0, "1 token"),
        line=f"The same message costs {ratio:.2f} times as many tokens in Kannada with o200k, the tokenizer of "
        "GPT-4o, GPT-4.1 and the o-series.",
        basis="measured",
        method="Tokens for the 960 parallel WMT24++ segments, Kannada over English, counted with the public tokenizer "
        "(kannada-llm-bench). Price, speed and context use scale with tokens.",
        sources=[Source("kannada-llm-bench token tax", pin.url, pin.ref)],
        notes=[
            f"Across {len(ratios)} distinct public tokenizers (tokenizers with identical counts count once) the ratio runs from {ratios[0]:.2f} to {ratios[-1]:.2f}.",
            "tiktoken 0.14 maps GPT-5 to o200k as well.",
            "Claude and Gemini are not measured: their tokenizers are not public and counting needs an API key.",
            "Answer quality in Kannada is not scored here; kannada-llm-bench has the test suite.",
        ],
        details={"tokenizer": chosen, "range": [ratios[0], ratios[-1]]},
    )
