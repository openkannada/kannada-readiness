# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Run every task and assemble 1 quarter's scorecard."""

from __future__ import annotations

import re
import statistics
from dataclasses import asdict

from .context import Context
from .http import now
from .scoring import BANDS, band
from .tasks import TASKS

QUARTER = re.compile(r"^20\d\d-Q[1-4]$")


def build(ctx: Context, quarter: str, edition: int, only: set[str] | None = None) -> dict:
    if not QUARTER.match(quarter):
        raise ValueError(f"{quarter!r} is not a quarter such as 2026-Q4")
    tasks = []
    for order, (task_id, evaluate) in enumerate(TASKS, start=1):
        if only and task_id not in only:
            continue
        result = evaluate(ctx)
        if result.id != task_id:
            raise ValueError(f"task {task_id} reported id {result.id}")
        tasks.append(result.to_json(order))
    index = round(statistics.fmean(t["score_exact"] for t in tasks))
    return {
        "scorecard": "Kannada readiness scorecard",
        "edition": edition,
        "quarter": quarter,
        "generated_at": now(),
        "scale": "0 to 100 per task: 100 means the task is as easy in Kannada as in English.",
        "bands": [asdict(b) for b in BANDS],
        "index": {
            "score": index,
            "band": band(index).label,
            "tasks": len(tasks),
            "method": "Mean of the task scores.",
        },
        "inputs": {
            "repos": {name: {"repo": p.repo, "ref": p.ref} for name, p in ctx.pins.repos.items()},
            "downloads": {name: {"url": d.url, "sha256": d.sha256} for name, d in ctx.pins.downloads.items()},
            "live": sorted(ctx.fetched),
        },
        "tasks": tasks,
    }
