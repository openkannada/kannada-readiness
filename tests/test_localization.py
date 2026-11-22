# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import pytest

from kannada_readiness.tasks.localization import gnome_counts

ROW = """
<a href="/languages/{lang}/gnome-51/ui/">
  <pre class="statistics_workflow"><span class="percentage"><b> 34%</b></span><span class="translated">  {t}</span><span class="fuzzy">  5729</span><span class="untranslated"> 14374</span></pre>
</a>
<a href="/languages/{lang}/gnome-51/doc/">
  <pre class="statistics_workflow"><span class="translated">    184</span><span class="fuzzy">   150</span><span class="untranslated">  8040</span></pre>
</a>
"""


def test_gnome_counts_read_the_kannada_interface_row_only():
    page = ROW.format(lang="km", t=1) + ROW.format(lang="kn", t=10132)
    assert gnome_counts(page, "gnome-51") == (10132, 30235)


def test_gnome_counts_fail_loudly_when_the_row_is_gone():
    with pytest.raises(ValueError):
        gnome_counts(ROW.format(lang="km", t=1), "gnome-51")
