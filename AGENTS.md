# Working on kannada-readiness

Instructions for anyone changing this repository, human or AI agent.

## What this is

The Kannada readiness scorecard: 12 everyday computer tasks, each scored from 0 to 100 by comparing Kannada with English. It is rerun each quarter with 1 command and published at openkannada.org/scorecard/.

## Commands

```sh
uv sync
uv run pytest                                  # offline, under 5 seconds
uv run ruff check . && uv run ruff format --check .
uvx reuse lint

uv run kready tasks                            # the task ids
uv run kready measure <name>                   # gov-pdfs, spelling, ocr-english, macos or all
uv run kready check-claims                     # refetch every claim's source page
uv run kready run --quarter 2026-Q4 --edition 0
uv run kready quarter 2026-Q4 --edition 0      # all of the above, in order
```

## Architecture

```text
src/kannada_readiness/
  cli.py          the kready command
  scorecard.py    runs the tasks and assembles results/<quarter>.json
  report.py       results/<quarter>.md
  scoring.py      the 3 ways a score is computed, and the color bands
  result.py       what every task reports
  context.py      shared inputs: HTTP clients, pins, claims
  pins.py         sources.toml: other repositories at a commit, checked downloads, live settings
  http.py         slow cached client with a request log
  claims.py       platform facts from claims/platforms.toml, and the staleness check
  hunspell.py     asks the hunspell command which words a dictionary accepts
  measure/        slow measurements that write committed files under data/
  tasks/          1 module per task
claims/platforms.toml   documented platform facts, 1 row per platform and capability
data/                   committed measurements and their inputs
results/                1 JSON and 1 Markdown file per quarter
scripts/macos-probe.swift
docs/methods.md
design/                 the page spec and mockup for openkannada.org/scorecard/
```

## Rules

- A score always compares Kannada with English on the same footing: the same text, the same pages, the same tools. When the English side cannot be measured, say so in the task's notes.
- Every external input is pinned in `sources.toml`, or read live and listed in the result's `inputs.live`.
- A documented claim needs a vendor page or a committed local check, and an exact quote of at most 15 words, or "absent from list" when the full list was read and has no Kannada ("absent from documentation" when the vendor documents no such feature). Mark a claim `unclear` rather than guessing; unclear rows are not scored.
- Never change a quarter's results by hand. Change the code or the data, rerun, and explain the change in the PR.
- No paid API without approved spend. Never contact a vendor or post anything from here.
- Every behavior change gets a test. For each new rule, remove it, confirm a test fails, then restore it.
- Comments only for what the code cannot say.

## Commits

Sign your commits and sign off on them for the DCO (`git commit -S -s`); see CONTRIBUTING.md. Add no AI attribution lines such as Co-Authored-By trailers.

## Writing

Plain short sentences, American spelling, digits for numbers, no em dashes, no hype.
