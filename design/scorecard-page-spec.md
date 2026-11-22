# openkannada.org/scorecard/: page spec

Draft for the site. The page shows 1 quarter's Kannada readiness scorecard from `results/<quarter>.json` in this repository. It follows the site's DESIGN.md: the sheet, Noto Sans Kannada and Noto Sans, 1 action color, glass only for what floats. The mockup is `design/mockup-light.png`, `design/mockup-dark.png` and `design/mockup-phone.png`, rendered from `design/mockup.html` by `design/render_mockup.py`.

## Job of the page

Answer in 1 screen: how much harder is everyday computing in Kannada than in English, task by task? Then let a reader drill into any task's numbers and sources. A journalist should be able to quote the index and 1 task line without scrolling.

## Search and metadata

- Title: "Kannada readiness scorecard: how hard is computing in Kannada? | Open Kannada". Pick the primary keyword with DataForSEO before launch; candidates are "kannada computing", "kannada language technology", "kannada software support".
- Meta description, 1 sentence: "12 everyday computer tasks, each scored from 0 to 100 for how close Kannada is to English, measured every quarter."
- 1-sentence definition near the top (see the hero).
- `Dataset` JSON-LD pointing at the repository's `results/<quarter>.json`, with `temporalCoverage` set to the quarter and `license` CC BY 4.0.
- Ask AI and the markdown mirror as on every inner page.

## Layout, top to bottom

### 1. Trail row and hero

- Trail: Home / Scorecard, with Ask AI at the right edge, as on every inner page.
- h1: "Kannada readiness scorecard".
- Answer sentence (`index` and `quarter` from the JSON): "In November 2026, 12 everyday computer tasks scored **N out of 100** in Kannada, where 100 means as easy as in English."
- Index tile on the right from 768px, under the sentence on phones: the index number large (Noto Sans 600, about 5rem), the band label beside it ("Behind"), and "Edition 0, 2026 Q4" in muted text. The number is foreground ink; the band shows as a 10px swatch next to its label, never as the number's color.
- No illustration in the hero. The score bars below are the picture.

### 2. The 12 tasks

This is the page. 1 row per task, in the JSON's `order`, which groups writing first (typing, spelling, fonts), then documents (old files, PDFs, OCR), then using the computer (apps, screen reader, dictation), then translation and AI. Order stays fixed across quarters so readers can compare editions.

Desktop and tablet (768px and up): a table on the sheet.

| Column | Content | Source field |
|---|---|---|
| Task | Title, 1 line, medium weight | `title` |
| Score | The number in foreground ink, then a bar on a 0 to 100 track | `score`, `band` |
| Kannada | Short phrase | `kannada.text` |
| English | Short phrase | `english.text` |
| | Chevron that opens the row | |

- Bar: 8px tall, full pill track in `--muted`, fill in the band color, 2px gap between fill and track end, square end at 0. Width of the track is the same for every row, so lengths compare at a glance.
- Under the title, in muted text and smaller: the task's `line`, 1 sentence. This is the "short line" a reader quotes; never more than 1.
- "measured" or "documented" as a small outlined pill after the title, from `basis`. A tooltip-free legend under the table says what each means.

Phones (below 768px): 1 card per task, stacked. Title on top; the number and the bar on the next row; then Kannada and English as 2 labeled lines; then the `line`. Cards are the sheet's sections, not glass.

Opening a row (a `details` element, no script needed) shows:

- the `question`, in 1 line;
- the `method`, 1 or 2 lines;
- `notes` as a short list, at most 4 items;
- "With Open Kannada's work:" and `with_open_kannada` when present, linking to that project's page;
- sources as small links with their check date or commit (`sources`).

### 3. Score scale

A 1-line legend below the table: 5 swatches with their ranges and labels.

| Range | Label | Light | Dark |
|---|---|---|---|
| 0 to 24 | Far behind | `#40c1bd` | `#005a58` |
| 25 to 49 | Behind | `#00a5a1` | `#007976` |
| 50 to 74 | Partway | `#008784` | `#0a9a96` |
| 75 to 94 | Close | `#006a68` | `#37bab6` |
| 95 to 100 | At parity | `#004e4d` | `#6dd9d5` |

- 1 teal hue, light to dark for higher scores in light mode, and the reverse in dark mode, so the strongest score is always the most visible. It passes the dataviz ordinal validator against both page surfaces (monotone lightness, visible steps, light end at 2:1 or more).
- Teal is a new data color. It is not indigo, which means "do this", and not rose or amber, which mark text in the editor. Add it to `design/tokens.json` as `--score-1` to `--score-5`, each a `light-dark()` pair.
- Color never carries the score alone: the number is always printed, and the band label appears in the legend and in the row's details.

### 4. What we build next

3 short cards for the 3 lowest-scoring tasks, each with 1 line on what Open Kannada is doing about it and a link. The text comes from the page's content file, not the JSON, since it is editorial. For edition 0 the lowest are expected to be old files, spell check and government PDFs; take the real 3 from the JSON at build time.

### 5. How we measure

3 bullets, then links:

- Every score compares Kannada with English on the same text, pages or tools.
- Measured tasks are rerun from code; documented ones cite the vendor's own page, rechecked each quarter.
- Every number, script and source is in the open repository (link when public), with the method in `docs/methods.md`.

Links: the methods doc, the results JSON, "Report a wrong claim" (an issue template).

### 6. Editions

A small list: "Edition 0, 2026 Q4" with the date; later editions add a row and a "change since last edition" arrow per task in the table (+3, -2), in foreground text with an up or down icon.

## Data contract

The page reads `results/<quarter>.json` at build time, copied into the site's `data/` folder by a script that pins the repository commit. Fields used: `edition`, `quarter`, `generated_at`, `index.score`, `index.band`, `bands[]` and for each of `tasks[]`: `order`, `id`, `title`, `question`, `score`, `band`, `basis`, `kannada.text`, `english.text`, `line`, `method`, `notes[]`, `with_open_kannada`, `sources[]`. Nothing on the page is typed by hand except sections 4 and 5.

## Accessibility and states

- The table is a real `<table>` with a caption; on phones the cards keep the same reading order.
- Each bar has `role="img"` and an `aria-label` such as "Score 6 of 100, far behind".
- Kannada examples inside notes (ಆದ್ದರಿಂದ, ಕರ್ನಾಟಕ) carry `lang="kn"`.
- Holds at 360, 390, 768, 1024, 1440 and 1920 pixels, light and dark, under the site's layout check.
- Without JavaScript everything works; rows open with `details`.

## Copy rules

Plain American English, digits, no em dashes, no hype words, no disclaimers. Each task gets exactly 1 sentence in the table (`line`). Kannada words in Kannada script.

## Not in scope

The chart of index over time (from edition 2 on), per-platform breakdown tables (the JSON has them in `details`; a later page can show them), and a Kannada version of the page (needs native review of every string).
