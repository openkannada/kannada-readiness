# Methods

The Kannada readiness scorecard asks 1 question of 12 everyday computer tasks: how much harder is this in Kannada than in English? Each task gets a score from 0 to 100. 100 means the task is as easy in Kannada as in English; 0 means it cannot be done with the tools people have.

## How a score is computed

Every task reduces to 1 of 3 comparisons, so every score reads the same way.

| Comparison | Formula | Example |
|---|---|---|
| Success rates | 100 x Kannada share / English share | 7% of Kannada PDFs search correctly against 70% of English ones: 10 |
| Error rates | 100 x English errors / Kannada errors | 30% of Kannada words wrong against 3% of English: 10 |
| Cost | 100 / (Kannada cost / English cost) | Twice the tokens: 50 |

Scores are capped at 100. The index is the mean of the 12 task scores. Bands: 0 to 24 far behind, 25 to 49 behind, 50 to 74 partway, 75 to 94 close, 95 to 100 at parity.

Each task is either **measured** (we ran the test) or **documented** (vendor documentation, or a check on a real machine). Documented tasks count platforms or tools: a yes is 1, a partial 0.5, a no 0. A platform we could not settle is marked unclear, listed, and left out of both sides.

## The 12 tasks

| # | Task | Metric | Basis | Script |
|---|---|---|---|---|
| 1 | Type a letter on a laptop and a phone | Half for a built-in Kannada keyboard, half for the KGP (Nudi) layout that Karnataka's offices use, on Windows 11, macOS, ChromeOS, Ubuntu, Android with Gboard and iOS. English: QWERTY everywhere | documented | `tasks/typing.py` |
| 2 | Spell-check a letter | Share of correct words flagged by Hunspell, on the 960 segments of WMT24++ en-kn_IN, a professionally translated parallel text. LibreOffice's kn_IN against its en_US, from the same commit. Numbers with endings (2019ರಲ್ಲಿ, 1990s) are skipped on both sides | measured | `measure/spelling.py` |
| 3 | Find a Kannada font that renders every letter | Share of the 37 free Kannada fonts fontqa tests whose every upright style draws all 1,851 modern test strings: no missing glyph, dotted circle, broken conjunct or arkavattu, and no 2 strings drawn the same. English: every Latin font covers the alphabet | measured | `tasks/fonts.py` |
| 4 | Open an old Nudi or Baraha file | Common document tools (Word, LibreOffice, Google Docs, Pages, Acrobat) that document a built-in legacy Kannada converter | documented | `tasks/legacy_files.py` |
| 5 | Search a government PDF | Of the PDFs from 50 Karnataka government sites that have a text layer, the share whose text comes out right. Kannada: Unicode, with under 15% of words broken. English: under 15% of words broken and at least 60% dictionary words. A text layer with under 20% dictionary words is unreadable in any language (some are Kannada in fonts with no Unicode map) and is left out of both sides | measured | `measure/gov_pdfs.py` |
| 6 | OCR a printed page | Word error rate of stock Tesseract (default page mode) on validated Wikisource pages printed since 1950, Kannada against English, scored here with 1 normalization for both | measured | `measure/ocr_text.py`, `measure/ocr_kannada.py`, `measure/ocr_english.py` |
| 7 | OCR an old book page | The same on pages printed from 1848 to 1948 | measured | as above |
| 8 | Use LibreOffice, Firefox and GNOME in Kannada | Mean share of interface strings translated: Weblate (LibreOffice UI), Pontoon (Firefox, approved strings), Damned Lies (interface strings of the current stable GNOME release) | measured, live | `tasks/localization.py` |
| 9 | Hear a screen reader read Kannada | Built-in screen readers with a free Kannada voice: Narrator, VoiceOver on macOS and iOS, TalkBack, ChromeVox, Orca | documented | `tasks/screen_reader.py` |
| 10 | Dictate a message | Built-in dictation that understands Kannada: Windows voice typing, Apple Dictation on macOS and iOS, Gboard, ChromeOS. Common Voice status is reported beside it | documented | `tasks/dictation.py` |
| 11 | Translate a paragraph | Common translators that offer Kannada: Google, Microsoft, DeepL, Apple, Firefox. Microsoft and Firefox are read from their public APIs | documented, live | `tasks/translation.py` |
| 12 | Ask an AI model in Kannada | Tokens for the same WMT24++ text, Kannada over English, with the tokenizer behind ChatGPT's GPT-4o to GPT-5 models (o200k) | measured | kannada-llm-bench |

## Fairness rules

- **Same footing.** Both languages get the same text (WMT24++ for spelling and tokens), the same kind of pages (validated Wikisource, split by the same years), the same engine and settings, and the same scoring.
- **Same kind of print.** The English OCR control takes only works of 60 or more scanned pages from English Wikisource's validated indexes, so it reads printed books, as the Kannada set does, and leaves out born-digital acts, court orders and letters, which OCR far more easily. 2 long court documents that pass that rule are excluded by name.
- **Resolution, checked 2 ways.** Both languages are read at the resolution Wikisource serves. Most Kannada scans are only 500 pixels wide, against 1280 for most English ones, so the scorecard checks that this does not decide the result: Kannada pages scanned 1200 pixels wide or more do no better than narrower ones, and the English pages are also run shrunk until their line pitch (pixels between text lines, measured as kannada-ocr-benchmark measures it) matches a Kannada scan of the same era. Pages that match shrinks below 40% of their size are left out, since there the measure locked onto twice the real line spacing. Each OCR task's notes give both checks and the score the shrunk English would give.
- **Same pages.** Both sides use validated pages only. The benchmark's degraded subset goes back into its era, since the English control has no degraded filter.
- **Same normalization.** Both languages are scored here with 1 normalization (`measure/ocr_text.py`): the benchmark's NFC, zero-width and anusvara rules, plus curly quotes and dashes folded to ASCII, line-end hyphens joined and whitespace collapsed.
- **When in doubt, favor Kannada.** The English PDF test adds a dictionary check that the Kannada test does not have, which can only lower the English share and raise the Kannada score.

## What is not measured yet, and how it will be

| Gap | Method for a later edition |
|---|---|
| Typing speed by layout | Keystrokes for the same parallel sentences: Kannada InScript and phonetic against English QWERTY |
| Spell checkers in Word, Gboard and Windows | The same false-alarm test, run through each product on a test machine |
| Paid and consumer OCR (Google Lens, Document AI, Sarvam) | kannada-ocr-benchmark adds them once spend is approved |
| Screen-reader voice quality | Native listeners rate the same 50 sentences on each platform; speech recognition error rate on the voice |
| Dictation accuracy | Word error rate on the same read sentences, once an open Kannada test set exists |
| Translation quality | Round-trip English to Kannada to English, against the same round trip through a high-resource language |
| AI answer quality | kannada-llm-bench's test suite, against an English version of the same items |
| Claude and Gemini token cost | Their token-counting APIs, which need a key |

## Rerunning each quarter

```sh
uv run kready quarter 2027-Q1 --edition 1
```

This reruns the slow measurements, refetches every documented claim's source page and lists the ones whose evidence phrase is gone, reads the live APIs, and writes `results/2027-Q1.json` and `.md`. Before it, move the refs in `sources.toml` to the newest results of kannada-ocr-benchmark, kannada-llm-bench, kannadi and kannada-spell, and the GNOME release in `[live]` if a new stable one shipped. Review every claim that `check-claims` lists, on the vendor page or on a device.

The government PDF figures stay fixed until the audit is rerun: its sample of 552 PDFs is in `data/gov-pdfs/audit-pdfs.csv`. The English OCR control set is fixed on purpose, so the English baseline does not move between editions.

## Known limits

- The government PDF sample is 552 PDFs from 50 sites; the Kannada share has a wide interval (the audit gives 2% to 13% for clean Kannada PDFs).
- The OCR control set is smaller than the Kannada benchmark (100 pages from 30 books), and English Wikisource has few validated printed books from after 1950, so the English modern figure has a wide interval.
- Line pitch matching uses an autocorrelation measure; a sparse or double-spaced page can give a misleading pitch, which is why that check is a note and not the score.
- Documented answers reflect vendor pages on the check date. A "no" for a legacy converter records that none is documented; a check on each tool would confirm it.
- "Every Latin font renders English" is taken from Google Fonts' Latin subset definition, not measured with fontqa.
- The index weights all 12 tasks equally. It is a summary, not a measure of any one task.
