# Kannada readiness scorecard

How much harder is an everyday computer task in Kannada than in English? This repository measures 12 such tasks each quarter and scores each from 0 to 100, where 100 means the task is as easy in Kannada as in English. In 2026-Q4 Kannada scores 35 of 100.

## Quick start

```sh
uv sync
uv run kready run --quarter 2026-Q4 --edition 0   # the scores, from the committed measurements
```

## Results, 2026-Q4

| # | Task | Score | Kannada | English |
|---|---|---|---|---|
| 1 | Type a letter on a laptop and a phone | 58 | 6 of 6 built in, 1 with KGP | 6 of 6 built in |
| 2 | Spell-check a letter | 6 | 44% of words flagged | 3% of words flagged |
| 3 | Find a Kannada font that renders every letter | 73 | 27 of 37 fonts | every Latin font |
| 4 | Open an old Nudi or Baraha file | 0 | 0 of 5 tools | 5 of 5 tools |
| 5 | Search a government PDF | 7 | 8 of 123 PDFs | 103 of 108 PDFs |
| 6 | OCR a printed page | 15 | 26% of words wrong | 4% of words wrong |
| 7 | OCR an old book page | 8 | 50% of words wrong | 4% of words wrong |
| 8 | Use LibreOffice, Firefox and GNOME in Kannada | 38 | 38% translated | 100% |
| 9 | Hear a screen reader read Kannada | 80 | 4 of 5 platforms | 5 of 5 platforms |
| 10 | Dictate a message | 25 | 1 of 4 platforms | 4 of 4 platforms |
| 11 | Translate a paragraph | 60 | 3 of 5 services | 5 of 5 services |
| 12 | Ask an AI model in Kannada | 55 | 1.83 tokens per English token | 1 token |

The index is the mean of the 12 scores. [results/2026-Q4.md](results/2026-Q4.md) has a line on each task and whether it was measured or documented, and [results/2026-Q4.json](results/2026-Q4.json) the raw results.

## What is compared

| # | Task | What is compared |
|---|---|---|
| 1 | Type a letter on a laptop and a phone | Built-in Kannada keyboards, and the KGP layout, on 6 platforms |
| 2 | Spell-check a letter | False alarms on the same correct text, LibreOffice's kn_IN against en_US |
| 3 | Find a Kannada font that renders every letter | Free Kannada fonts that draw every modern letter and conjunct (fontqa) |
| 4 | Open an old Nudi or Baraha file | Common document tools that convert legacy Kannada text |
| 5 | Search a government PDF | Karnataka government PDFs whose text layer searches correctly, Kannada against English |
| 6 | OCR a printed page | Tesseract word errors on modern print, Kannada against English |
| 7 | OCR an old book page | The same on print from 1848 to 1948 |
| 8 | Use LibreOffice, Firefox and GNOME in Kannada | Share of each interface translated |
| 9 | Hear a screen reader read Kannada | Built-in screen readers with a Kannada voice |
| 10 | Dictate a message | Built-in dictation that understands Kannada |
| 11 | Translate a paragraph | Common translators that offer Kannada |
| 12 | Ask an AI model in Kannada | Tokens for the same message, Kannada over English |

[docs/methods.md](docs/methods.md) explains every metric, and [design/](design/) holds the draft page for the scorecard on openkannada.org.

## Run it

Needs Python 3.12 or 3.13, [uv](https://docs.astral.sh/uv/), `hunspell`, `pdftotext` (poppler), `tesseract` and `gh`. The macOS probe needs a Mac.

```sh
uv sync
uv run kready quarter 2026-Q4 --edition 0   # every measurement, the claim check, then the scores
uv run kready run --quarter 2026-Q4 --edition 0   # the scores alone, from the committed measurements
```

## Related

The Open Kannada tools that work on these gaps:

- [kannadi](https://github.com/openkannada/kannadi): opens old Nudi and Baraha files (task 4) and makes legacy-font PDFs searchable (task 5).
- [kannada-spell](https://github.com/openkannada/kannada-spell): a Kannada spelling dictionary that understands word endings (task 2).
- [kannada-ocr](https://github.com/openkannada/kannada-ocr): a Tesseract model fine-tuned for old Kannada print (tasks 6 and 7).
- [kannada-llm-bench](https://github.com/openkannada/kannada-llm-bench): the token tax behind task 12.
- [nudi-keyboard](https://github.com/openkannada/nudi-keyboard): the KGP layout for Keyman (task 1).

## License

Code: MIT or Apache-2.0, at your choice. Results, claims and docs: CC BY 4.0. `data/ocr-english/pages.jsonl` holds English Wikisource text under CC BY-SA 4.0. See [REUSE.toml](REUSE.toml).

Part of [Open Kannada](https://github.com/openkannada), free and open-source tools that make Kannada work properly on computers. Open Kannada is supported by [DataRavel Inc. (dba Luminik)](https://www.luminik.io).
