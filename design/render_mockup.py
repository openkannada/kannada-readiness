# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Render the scorecard page mockup from a quarter's results, then screenshot it with headless Chrome.

    uv run python design/render_mockup.py results/2026-Q4.json

Writes design/mockup.html and design/mockup-{light,dark,phone}.png. Fonts come from a sibling
checkout of the site (../kannadi-site) when it is there, else from the system.
"""

from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONTS = "../../kannadi-site/src/fonts"

CSS = """
@font-face { font-family: "Noto Sans"; src: url("FONTS/noto-sans-latin-wght-normal.woff2") format("woff2"); font-weight: 100 900; }
@font-face { font-family: "Noto Sans Kannada"; src: url("FONTS/noto-sans-kannada-kannada-wght-normal.woff2") format("woff2"); font-weight: 100 900; }
:root {
  color-scheme: light dark;
  --background: light-dark(oklch(0.972 0.006 262), oklch(0.165 0.014 268));
  --foreground: light-dark(oklch(0.2 0.025 268), oklch(0.95 0.006 262));
  --card: light-dark(oklch(1 0 0), oklch(0.205 0.016 268));
  --primary: light-dark(oklch(0.46 0.19 277), oklch(0.74 0.13 277));
  --muted: light-dark(oklch(0.955 0.006 262), oklch(0.24 0.014 268));
  --muted-foreground: light-dark(oklch(0.46 0.022 268), oklch(0.74 0.018 265));
  --border: light-dark(oklch(0.895 0.01 265), oklch(0.31 0.016 268));
  --field-turmeric: light-dark(oklch(0.86 0.15 85 / 0.7), oklch(0.62 0.13 75 / 0.22));
  --field-indigo: light-dark(oklch(0.7 0.14 277 / 0.5), oklch(0.45 0.17 277 / 0.32));
  --shadow-sheet: 0 1px 2px oklch(0.2 0.03 268 / 0.05), 0 12px 48px -24px light-dark(oklch(0.2 0.04 268 / 0.25), oklch(0 0 0 / 0.7));
  BANDVARS
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"] { color-scheme: dark; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--background); color: var(--foreground);
  font-family: "Noto Sans", "Noto Sans Kannada", system-ui, sans-serif; font-size: 16px; line-height: 1.55; }
.fields { position: fixed; inset: 0; z-index: -1; filter: blur(90px); }
.fields::before, .fields::after { content: ""; position: absolute; border-radius: 50%; }
.fields::before { width: 40rem; height: 28rem; right: -8rem; top: -10rem; background: var(--field-turmeric); }
.fields::after { width: 36rem; height: 30rem; left: -14rem; top: 20rem; background: var(--field-indigo); }
.column { max-width: 54rem; margin: 0 auto; padding: 0 16px; }
header.site { max-width: 72rem; margin: 0 auto; padding: 18px 16px; display: flex; align-items: center; gap: 10px; font-weight: 620; }
.mark { width: 28px; height: 28px; border-radius: 8px; background: var(--primary); color: light-dark(#fff, oklch(0.165 0.014 268));
  display: grid; place-items: center; font-family: "Noto Sans Kannada"; font-weight: 640; font-size: 17px; }
.trail { font-size: 14px; color: var(--muted-foreground); margin: 8px 0 20px; display: flex; justify-content: space-between; }
.ask { border: 1px solid var(--border); border-radius: 999px; padding: 2px 12px; }
.hero { display: grid; gap: 24px; grid-template-columns: 1fr; align-items: end; margin-bottom: 28px; }
@media (min-width: 768px) { .hero { grid-template-columns: 1fr 15rem; } }
h1 { font-size: 2.75rem; line-height: 1.1; letter-spacing: -0.02em; font-weight: 600; margin: 0 0 14px; text-wrap: balance; }
.answer { font-size: 1.2rem; margin: 0; max-width: 34rem; }
.index { background: var(--card); border-radius: 22px; box-shadow: var(--shadow-sheet); padding: 18px 20px; }
.index .num { font-size: 4.5rem; font-weight: 600; line-height: 1; letter-spacing: -0.03em; }
.index .num small { font-size: 1.1rem; color: var(--muted-foreground); font-weight: 500; letter-spacing: 0; }
.index .meta { color: var(--muted-foreground); font-size: 14px; margin-top: 8px; }
.sw { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: 0; }
.sheet { background: var(--card); border-radius: 28px; box-shadow: var(--shadow-sheet); padding: 8px 24px 20px; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; }
col.c-task { width: 44%; } col.c-score { width: 22%; } col.c-k, col.c-e { width: 15%; } col.c-chev { width: 4%; }
caption { text-align: left; font-weight: 600; font-size: 1.15rem; padding: 14px 0 6px; }
th { text-align: left; font-size: 13px; font-weight: 500; color: var(--muted-foreground); padding: 8px 10px 8px 0; border-bottom: 1px solid var(--border); }
td { padding: 12px 10px 12px 0; border-bottom: 1px solid var(--border); vertical-align: top; font-size: 14.5px; }
tr:last-child td { border-bottom: 0; }
.title { font-weight: 560; font-size: 15.5px; }
.line { color: var(--muted-foreground); font-size: 13.5px; margin-top: 2px; }
.basis { font-size: 11.5px; border: 1px solid var(--border); border-radius: 999px; padding: 0 7px; margin-left: 6px; color: var(--muted-foreground); font-weight: 500; white-space: nowrap; }
.score { display: flex; align-items: center; gap: 10px; }
.score b { font-size: 1.25rem; font-weight: 600; width: 2.2rem; text-align: right; font-variant-numeric: tabular-nums; }
.track { flex: 1; height: 8px; border-radius: 999px; background: var(--muted); overflow: hidden; }
.fill { height: 100%; border-radius: 0 999px 999px 0; }
.chev { color: var(--muted-foreground); width: 1rem; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: var(--muted-foreground); padding: 14px 0 0; }
h2 { font-size: 1.5rem; font-weight: 600; margin: 40px 0 12px; letter-spacing: -0.01em; }
.next { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr)); }
.card { background: var(--card); border-radius: 22px; box-shadow: var(--shadow-sheet); padding: 16px 18px; }
.card .t { font-weight: 600; } .card p { margin: 6px 0 10px; color: var(--muted-foreground); font-size: 14.5px; }
.card a, .links a { color: var(--primary); text-decoration: none; font-weight: 500; font-size: 14.5px; }
ul.how { padding-left: 1.1rem; margin: 0 0 12px; } ul.how li { margin: 4px 0; }
.links { display: flex; gap: 18px; flex-wrap: wrap; }
footer { color: var(--muted-foreground); font-size: 13px; padding: 40px 0 48px; }

@media (max-width: 767px) {
  h1 { font-size: 2rem; }
  .sheet { padding: 4px 14px 14px; border-radius: 22px; }
  table, caption, tbody, tr, td { display: block; width: 100%; }
  thead { display: none; }
  tr { border-bottom: 1px solid var(--border); padding: 12px 0; }
  td { border: 0; padding: 2px 0; }
  td.k::before { content: "Kannada: "; color: var(--muted-foreground); }
  td.e::before { content: "English: "; color: var(--muted-foreground); }
  .chev { display: none; }
  .score { min-width: 0; margin: 6px 0; }
  .score b { text-align: left; width: auto; min-width: 2rem; }
}
"""

NEXT = {
    "legacy-files": (
        "kannadi converter",
        "Converts Nudi, Baraha and 4 other legacy encodings in the browser and on the command line.",
        "/convert/",
    ),
    "spell-check": (
        "Kannada spell check",
        "A new Hunspell dictionary that knows Kannada's suffixes, flagging half as many correct words.",
        "/spell-check/",
    ),
    "gov-pdf-search": (
        "Government PDF audit",
        "An audit of 552 government PDFs found which offices still publish legacy-coded text.",
        "/convert/",
    ),
    "dictation": (
        "Common Voice Kannada",
        "Next: finish translating the Common Voice site and gather 5,000 public-domain sentences so Kannada can go live.",
        "/",
    ),
    "ocr-old-book": (
        "Kannada OCR",
        "A Tesseract model fine-tuned on Kannada print, scored on proofread Wikisource pages.",
        "/ocr/",
    ),
    "ocr-print": (
        "Kannada OCR",
        "A Tesseract model fine-tuned on Kannada print, scored on proofread Wikisource pages.",
        "/ocr/",
    ),
    "apps-in-kannada": (
        "Localization sprint",
        "Next: a LibreOffice and Firefox translation sprint with a shared Kannada glossary.",
        "/",
    ),
}


def esc(text: str) -> str:
    return html.escape(str(text))


def page(card: dict, fonts: str) -> str:
    {b["label"]: b for b in card["bands"]}
    band_vars = " ".join(
        f"--score-{i}: light-dark({b['light']}, {b['dark']});" for i, b in enumerate(card["bands"], start=1)
    )
    band_index = {b["label"]: i for i, b in enumerate(card["bands"], start=1)}
    rows = []
    for t in card["tasks"]:
        color = f"var(--score-{band_index[t['band']]})"
        rows.append(
            f"<tr><td><div class=title>{esc(t['title'])}<span class=basis>{esc(t['basis'])}</span></div>"
            f"<div class=line>{esc(t['line'])}</div></td>"
            f'<td><div class=score role=img aria-label="Score {t["score"]} of 100, {esc(t["band"]).lower()}"><b>{t["score"]}</b>'
            f'<div class=track><div class=fill style="width:{max(t["score"], 1)}%;background:{color}"></div></div></div></td>'
            f"<td class=k><span class=kn-side>{esc(t['kannada']['text'])}</span></td>"
            f"<td class=e><span class=en-side>{esc(t['english']['text'])}</span></td><td class=chev>&#8964;</td></tr>"
        )
    legend = "".join(
        f'<span><span class=sw style="background:var(--score-{i})"></span>{b["low"]} to '
        f"{(card['bands'][i]['low'] - 1) if i < len(card['bands']) else 100} {esc(b['label']).lower()}</span>"
        for i, b in enumerate(card["bands"], start=1)
    )
    lowest = sorted(card["tasks"], key=lambda t: t["score"])
    cards, seen = [], set()
    for t in lowest:
        if t["id"] in NEXT and NEXT[t["id"]][0] not in seen:
            name, text, _ = NEXT[t["id"]]
            seen.add(name)
            cards.append(
                f"<div class=card><div class=t>{esc(t['title'])}: {t['score']}</div><p>{esc(text)}</p><a href=#>{esc(name)}</a></div>"
            )
        if len(cards) == 3:
            break
    index = card["index"]
    quarter = card["quarter"].replace("-", " ")
    return f"""<!doctype html>
<html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Kannada readiness scorecard</title><style>{CSS.replace("FONTS", fonts).replace("BANDVARS", band_vars)}</style></head>
<body><div class=fields></div>
<header class=site><span class=mark>ಕ</span>Open Kannada</header>
<main class=column>
<div class=trail><span>Home / Scorecard</span><span class=ask>Ask AI</span></div>
<section class=hero><div><h1>Kannada readiness scorecard</h1>
<p class=answer>In November 2026, 12 everyday computer tasks scored <b>{index["score"]} out of 100</b> in Kannada, where 100 means as easy as in English.</p></div>
<div class=index><div class=num>{index["score"]}<small> / 100</small></div>
<div class=meta><span class=sw style="background:var(--score-{band_index[index["band"]]})"></span>{esc(index["band"])}. Edition {card["edition"]}, {quarter}</div></div></section>
<div class=sheet><table><caption>12 tasks, Kannada against English</caption>
<colgroup><col class=c-task><col class=c-score><col class=c-k><col class=c-e><col class=c-chev></colgroup><thead><tr><th>Task</th><th>Score</th><th>Kannada</th><th>English</th><th></th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<div class=legend>{legend}</div></div>
<h2>What we build next</h2><div class=next>{"".join(cards)}</div>
<h2>How we measure</h2>
<ul class=how><li>Every score compares Kannada with English on the same text, pages or tools.</li>
<li>Measured tasks rerun from code; documented ones cite the vendor's own page, rechecked each quarter.</li>
<li>Every number, script and source is in the open repository.</li></ul>
<div class=links><a href=#>Methods</a><a href=#>Results as JSON</a><a href=#>Report a wrong claim</a></div>
<footer>Edition {card["edition"]}, {quarter}. Next edition: 2027 Q1. Results under CC BY 4.0.</footer>
</main></body></html>
"""


def screenshot(source: Path, out: Path, width: int, height: int, theme: str) -> None:
    """Headless Chrome keeps a minimum window width, so a phone view renders inside an iframe of
    the phone's width, which gives the page a true 390px viewport."""
    themed = HERE / f".mockup-{theme}.html"
    frame = HERE / ".mockup-frame.html"
    themed.write_text(
        source.read_text(encoding="utf-8").replace("<html lang=en>", f'<html lang=en data-theme="{theme}">'),
        encoding="utf-8",
    )
    frame.write_text(
        f'<!doctype html><body style="margin:0"><iframe src="{themed.name}" '
        f'style="border:0;width:{width}px;height:{height}px"></iframe></body>',
        encoding="utf-8",
    )
    window = max(width, 800)
    try:
        for attempt in range(5):
            with tempfile.TemporaryDirectory() as scratch:
                done = subprocess.run(
                    [
                        CHROME,
                        "--headless=new",
                        "--disable-gpu",
                        "--hide-scrollbars",
                        f"--user-data-dir={scratch}",
                        f"--window-size={window},{height}",
                        f"--screenshot={out}",
                        frame.as_uri(),
                    ],
                    capture_output=True,
                    timeout=60,
                )
            # Headless Chrome on macOS sometimes exits early while the display sleeps.
            if done.returncode == 0:
                break
            if attempt == 4:
                raise RuntimeError(f"Chrome failed 5 times: {done.stderr.decode(errors='replace')[-800:]}")
            time.sleep(3)
        if window != width:
            from PIL import Image

            Image.open(out).crop((0, 0, width, height)).save(out)
    finally:
        themed.unlink(missing_ok=True)
        frame.unlink(missing_ok=True)


def main() -> None:
    card = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    fonts = FONTS if (HERE / FONTS).exists() else "missing"
    target = HERE / "mockup.html"
    target.write_text(page(card, fonts), encoding="utf-8")
    if not shutil.which(CHROME) and not Path(CHROME).exists():
        print("Chrome not found; wrote design/mockup.html only")
        return
    screenshot(target, HERE / "mockup-light.png", 1440, 2300, "light")
    screenshot(target, HERE / "mockup-dark.png", 1440, 2300, "dark")
    screenshot(target, HERE / "mockup-phone.png", 390, 3300, "light")


if __name__ == "__main__":
    main()
