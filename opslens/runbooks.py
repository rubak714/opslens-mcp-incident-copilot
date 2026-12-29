"""Reads the runbooks and finds the right one, or says that there is none.

The search is a plain word search. It is the baseline: a smarter search has to beat it first.
"""

import math
import re

from opslens.fixtures import DATA
from opslens.schemas import Runbook, RunbookMatch, RunbookSearch, RunbookSection

# One shared word proves little: "server" alone appears in very different problems.
MIN_WORDS = 2
MAX_MATCHES = 3

STOP_WORDS = set(
    "a about after an and are as at be but by can do does for from has have how i in into is it "
    "its me my no not now of on or our out since so than that the them then there they this to up "
    "was we what when where which will with you your".split()
)


def words(text: str) -> set[str]:
    # A set forgets doubles. I want to know which words are there, not how often.
    found = set(re.findall(r"[a-z0-9]+", text.lower())) - STOP_WORDS
    # Cut a plural "s", so that "reports" finds "report". Single letters come from "can't" or "I'm".
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in found if len(w) > 1}


def parse(text: str) -> Runbook:
    """Cut one runbook file into its header and its sections.

    Every section gets its own citation. "See the guide" does not help at three in the morning,
    "see version 1, section 2" does.
    """
    _, header, body = text.split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
    sections = []
    for number, part in enumerate(body.split("## ")[1:], 1):
        heading, section_text = part.split("\n", 1)
        citation = f"{fields['runbook_id']}@v{fields['version']}#{number}"
        sections.append(
            RunbookSection(citation=citation, heading=heading, text=section_text.strip())
        )
    return Runbook(**fields, sections=sections)


def load_runbooks() -> list[Runbook]:
    files = sorted((DATA / "runbooks").glob("*.md"))
    return [parse(file.read_text(encoding="utf-8")) for file in files]


def search(query: str, runbooks: list[Runbook]) -> RunbookSearch:
    """Compare the query with the title and the symptoms of every current runbook."""
    # Old versions stay out. A correct answer from an old guide can still be wrong today.
    current = [r for r in runbooks if r.status == "current"]
    texts = [words(f"{r.title} {r.sections[0].text}") for r in current]
    matches = []
    for runbook, text in zip(current, texts):
        shared = words(query) & text
        if len(shared) < MIN_WORDS:
            continue
        # A word that few runbooks contain says more than a word that all of them contain.
        score = sum(math.log(1 + len(texts) / sum(w in t for t in texts)) for w in shared)
        matches.append(
            RunbookMatch(
                runbook_id=runbook.runbook_id,
                title=runbook.title,
                version=runbook.version,
                score=round(score, 2),
                matched_words=sorted(shared),
            )
        )
    # The minus sign turns the order around, so that the best match comes first.
    matches.sort(key=lambda match: -match.score)
    result = "found" if matches else "no_evidence"
    return RunbookSearch(result=result, matches=matches[:MAX_MATCHES])
