"""The public pages must work without a server, and they must say that they are recorded."""

import re
import subprocess
import sys

from opslens.fixtures import ROOT


def test_the_demo_has_no_dead_links_and_no_buttons(tmp_path):
    # A second process, because the script changes settings that other tests need.
    subprocess.run(
        [sys.executable, "-m", "scripts.build_demo", str(tmp_path)], cwd=ROOT, check=True
    )
    pages = list(tmp_path.glob("*.html"))
    assert len(pages) == 28
    for page in pages:
        text = page.read_text(encoding="utf-8")
        assert "Recorded demo." in text
        assert "<form" not in text
        for link in re.findall(r'href="([^"]+)"', text):
            assert link.startswith("https://") or (tmp_path / link).exists(), link
