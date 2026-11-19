# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The kready command."""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
from pathlib import Path

from . import claims, report
from .context import Context
from .measure import gov_pdfs, ocr_english, spelling
from .scorecard import build
from .tasks import TASKS

ROOT = Path(__file__).resolve().parents[2]
MEASUREMENTS = ("gov-pdfs", "spelling", "ocr-english", "macos")


def _dictionaries(ctx: Context) -> dict[str, Path]:
    """The 3 Hunspell dictionaries, unpacked into the cache."""
    folder = ctx.root / "cache" / "dict"
    paths = {}
    for name, files in {
        "kannada": {"aff": ctx.download("hunspell_kn_aff"), "dic": ctx.download("hunspell_kn_dic")},
        "english": {"aff": ctx.download("hunspell_en_aff"), "dic": ctx.download("hunspell_en_dic")},
    }.items():
        (folder / name).mkdir(parents=True, exist_ok=True)
        for ext, source in files.items():
            (folder / name / f"dict.{ext}").write_bytes(source.read_bytes())
        paths[name] = folder / name / "dict"
    (folder / "open_kannada").mkdir(parents=True, exist_ok=True)
    for ext in ("aff", "dic"):
        (folder / "open_kannada" / f"dict.{ext}").write_bytes(ctx.repo_file("kannada_spell", f"dict/kn_IN.{ext}"))
    paths["open_kannada"] = folder / "open_kannada" / "dict"
    return paths


def measure(ctx: Context, name: str) -> None:
    if name == "gov-pdfs":
        out = ctx.data("gov-pdfs", "english-text-layers.jsonl")
        gov_pdfs.measure(ctx.data("gov-pdfs", "audit-pdfs.csv"), _dictionaries(ctx)["english"], out)
    elif name == "spelling":
        d = _dictionaries(ctx)
        result = spelling.measure(ctx.download("wmt24pp"), d["kannada"], d["english"], d["open_kannada"])
        _write_json(ctx.data("spelling", "wmt24pp-false-alarms.json"), result)
    elif name == "ocr-english":
        folder = ctx.data("ocr-english")
        folder.mkdir(parents=True, exist_ok=True)
        if not (folder / "pages.jsonl").exists():
            ocr_english.collect(ctx.cached, folder / "pages.jsonl")
        widths = ocr_english.kannada_widths(ctx.repo_file("ocr_benchmark", "gold/pages.jsonl").decode("utf-8"))
        tessdata = ctx.download("tesseract_eng").parent
        images = ctx.root / "cache" / "ocr-english"
        ocr_english.run(ctx.cached, folder / "pages.jsonl", widths, tessdata, images, folder / "outputs.jsonl")
        _write_json(
            folder / "scores.json",
            ocr_english.score(folder / "pages.jsonl", folder / "outputs.jsonl") | {"widths": widths},
        )
    elif name == "macos":
        if platform.system() != "Darwin":
            print("skipped: the macOS probe runs only on macOS", file=sys.stderr)
            return
        probe = subprocess.run(
            ["swift", str(ctx.root / "scripts" / "macos-probe.swift")],
            capture_output=True,
            text=True,
            check=True,
        )
        _write_json(ctx.data("local", "macos.json"), json.loads(probe.stdout))
    else:
        raise ValueError(f"unknown measurement {name}")


def _write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def run(ctx: Context, quarter: str, edition: int, only: set[str] | None) -> Path:
    card = build(ctx, quarter, edition, only)
    out = ctx.root / "results" / f"{quarter}.json"
    _write_json(out, card)
    (ctx.root / "results" / f"{quarter}.md").write_text(report.markdown(card), encoding="utf-8")
    for task in card["tasks"]:
        print(f"{task['score']:>3}  {task['title']}")
    print(f"{card['index']['score']:>3}  Index ({card['index']['tasks']} tasks)")
    return out


def check_claims(ctx: Context) -> int:
    problems = claims.stale(ctx.live, ctx.claims)
    for claim, reason in problems:
        print(f"{claim.capability} / {claim.platform}: {reason} ({claim.source})")
    print(f"{len(problems)} of {len(ctx.claims)} claims need a look")
    return len(problems)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kready", description="The Kannada readiness scorecard")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run", help="score every task and write results/<quarter>.json and .md")
    p.add_argument("--quarter", required=True)
    p.add_argument("--edition", type=int, required=True)
    p.add_argument("--only", help="comma-separated task ids")
    p.add_argument("--cached", action="store_true", help="answer live sources from the last run's cache")
    p = sub.add_parser("measure", help="rerun 1 slow measurement and write its file under data/")
    p.add_argument("name", choices=(*MEASUREMENTS, "all"))
    sub.add_parser("check-claims", help="refetch every documented claim's source and report the changed ones")
    p = sub.add_parser("quarter", help="every measurement, the claim check, then run: the quarterly command")
    p.add_argument("quarter")
    p.add_argument("--edition", type=int, required=True)
    sub.add_parser("tasks", help="list the task ids")
    args = parser.parse_args(argv)

    ctx = Context.create(ROOT, refresh_live=not getattr(args, "cached", False))
    if args.command == "run":
        run(ctx, args.quarter, args.edition, set(args.only.split(",")) if args.only else None)
    elif args.command == "measure":
        for name in MEASUREMENTS if args.name == "all" else (args.name,):
            measure(ctx, name)
    elif args.command == "check-claims":
        return 1 if check_claims(ctx) else 0
    elif args.command == "quarter":
        for name in MEASUREMENTS:
            measure(ctx, name)
        check_claims(ctx)
        run(ctx, args.quarter, args.edition, None)
    elif args.command == "tasks":
        for task_id, _ in TASKS:
            print(task_id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
