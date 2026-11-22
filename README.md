# Kannada readiness scorecard

How much harder is an everyday computer task in Kannada than in English? This repository measures 12 such tasks each quarter and scores each one from 0 to 100, where 100 means the task is as easy in Kannada as in English.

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

The latest results are in [results/2026-Q4.json](results/2026-Q4.json), with a readable table in [results/2026-Q4.md](results/2026-Q4.md). [docs/methods.md](docs/methods.md) explains every metric, and [design/](design/) holds the draft page for openkannada.org/scorecard/.

## Run it

Needs Python 3.12 or 3.13, [uv](https://docs.astral.sh/uv/), `hunspell`, `pdftotext` (poppler), `tesseract` and `gh`. The macOS probe needs a Mac.

```sh
uv sync
uv run kready quarter 2026-Q4 --edition 0   # every measurement, the claim check, then the scores
uv run kready run --quarter 2026-Q4 --edition 0   # the scores alone, from the committed measurements
```

## License

Code: MIT or Apache-2.0, at your choice. Results, claims and docs: CC BY 4.0. `data/ocr-english/pages.jsonl` holds English Wikisource text under CC BY-SA 4.0. See [REUSE.toml](REUSE.toml).
