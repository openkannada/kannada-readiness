# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Use LibreOffice, Firefox and GNOME in Kannada."""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..context import Context
from ..result import Side, Source, TaskResult
from ..scoring import from_shares

WEBLATE = "https://translations.documentfoundation.org/api/projects/libo_ui-master/languages/"
PONTOON = "https://pontoon.mozilla.org/api/v2/kn/firefox/"
GNOME = "https://l10n.gnome.org"


@dataclass(frozen=True)
class Progress:
    app: str
    translated: int
    total: int
    url: str

    @property
    def share(self) -> float:
        return self.translated / self.total


def libreoffice(ctx: Context) -> Progress:
    row = next(r for r in ctx.live_json(WEBLATE) if r["code"] == "kn")
    return Progress("LibreOffice", row["translated"], row["total"], WEBLATE)


def firefox(ctx: Context) -> Progress:
    data = ctx.live_json(PONTOON)
    return Progress("Firefox", data["approved_strings"], data["total_strings"], PONTOON)


def gnome_counts(release_page: str, release: str) -> tuple[int, int]:
    """Kannada's translated and total interface strings from a Damned Lies release page."""
    row = re.search(
        rf'href="/languages/kn/{re.escape(release)}/ui/">\s*<pre class="statistics_workflow">.*?'
        r'class="translated">\s*(\d+)<.*?class="fuzzy">\s*(\d+)<.*?class="untranslated">\s*(\d+)<',
        release_page,
        re.S,
    )
    if not row:
        raise ValueError(f"no Kannada interface row on the {release} page")
    translated, fuzzy, untranslated = map(int, row.groups())
    return translated, translated + fuzzy + untranslated


def gnome(ctx: Context) -> Progress:
    """Interface strings of the current stable GNOME release, read from its release page: 1 request,
    where the per-module API takes about 100 and is rate-limited."""
    release = ctx.pins.live["gnome_release"]
    url = f"{GNOME}/releases/{release}/"
    translated, total = gnome_counts(ctx.live_text(url), release)
    return Progress(f"GNOME {release.removeprefix('gnome-')}", translated, total, url)


def evaluate(ctx: Context) -> TaskResult:
    apps = [libreoffice(ctx), firefox(ctx), gnome(ctx)]
    mean = sum(a.share for a in apps) / len(apps)
    listed = ", ".join(f"{a.app} {a.share:.0%}" for a in apps)
    return TaskResult(
        id="apps-in-kannada",
        title="Use LibreOffice, Firefox and GNOME in Kannada",
        question="What share of each app's interface is translated into Kannada?",
        score=from_shares(mean, 1.0),
        kannada=Side(round(mean, 4), f"{mean:.0%} translated on average"),
        english=Side(1.0, "100%, the source language"),
        line=f"Translated into Kannada: {listed}. The rest shows in English.",
        basis="measured",
        method="Translated interface strings over all strings, from each project's translation platform: "
        "Weblate for LibreOffice, Pontoon for Firefox (approved strings), Damned Lies for GNOME.",
        sources=[Source(a.app, a.url) for a in apps],
        notes=[
            "Read live from the platforms' public APIs on the run date.",
        ],
        details={
            "apps": [
                {
                    "app": a.app,
                    "translated": a.translated,
                    "total": a.total,
                    "share": round(a.share, 4),
                }
                for a in apps
            ]
        },
    )
