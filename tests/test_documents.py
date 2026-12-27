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
    text = page.read_text(encoding="utf-8")
    links = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text)
    for link in links:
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


def test_the_chart_comes_from_the_recorded_runs():
    assert report.CHART.read_text(encoding="utf-8") == report.chart()


def test_every_table_has_the_same_width():
    for page in PAGES:
        text = page.read_text(encoding="utf-8")
        for head in re.findall(r"<table>\n<tr>\n(.*?)</tr>", text, re.DOTALL):
            assert sum(int(width) for width in re.findall(r'width="(\d+)"', head)) == 840
