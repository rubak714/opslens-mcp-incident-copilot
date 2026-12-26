"""A broken link in the README is a bad first impression, so the links are tested too."""

import re
from pathlib import Path

import pytest

from scripts import report

ROOT = Path(__file__).parent.parent
PAGES = [ROOT / "README.md", ROOT / "data" / "README.md", *sorted((ROOT / "docs").glob("*.md"))]


def anchors(page: Path) -> set[str]:
    headings = re.findall(r"^#+ (.+)$", page.read_text(encoding="utf-8"), re.MULTILINE)
    # GitHub keeps the invisible character U+FE0F of some emoji, and then the link does not match.
    return {re.sub(r"[^\w\- \uFE0F]", "", h.lower()).replace(" ", "-") for h in headings}


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.name)
def test_local_links_lead_somewhere(page):
    for link in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
        if link.startswith("http"):
            continue
        path, _, anchor = link.partition("#")
        target = page.parent / path if path else page
        assert target.exists(), link
        assert not anchor or anchor in anchors(target), link


@pytest.mark.parametrize("page", ["README.md", "docs/05-evaluation.md"])
def test_the_numbers_come_from_the_recorded_runs(page):
    text = (ROOT / page).read_text(encoding="utf-8")
    assert "<!-- summary:start -->" in text
    assert report.fill(text) == text
