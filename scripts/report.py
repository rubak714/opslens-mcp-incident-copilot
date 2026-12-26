"""Writes the numbers of the recorded runs into the README and docs/05-evaluation.md.

Run it after scripts.evaluate: python -m scripts.report
"""

import re

from opslens.evaluation import (
    RESULTS,
    cites_deciding_evidence,
    load_answers,
    load_runs,
    right_cause,
    summarise,
)
from opslens.fixtures import ROOT


def tables() -> dict[str, str]:
    answers = load_answers()
    agent, baseline = load_runs(RESULTS / "agent.json"), load_runs(RESULTS / "baseline.json")
    left, right = summarise(agent, answers), summarise(baseline, answers)
    summary = ["| Question | Agent | Fixed rules |", "|---|---|---|"]
    summary += [f"| {name} | {left[name]} | {right[name]} |" for name in left]

    def cell(run, expected) -> str:
        cause = run.answer.cause if run.answer else "no answer"
        if not right_cause(run, expected):
            return f"❌ {cause}"
        return f"✅ {cause}" + ("" if cites_deciding_evidence(run, expected) else ", weak evidence")

    cases = ["| Incident | Answer key | Agent | Fixed rules |", "|---|---|---|---|"]
    for i, expected in answers.items():
        cells = f"{cell(agent[i], expected)} | {cell(baseline[i], expected)}"
        cases.append(f"| {i} | {expected['cause']} | {cells} |")
    return {"summary": "\n".join(summary), "cases": "\n".join(cases)}


def fill(text: str) -> str:
    """Replace everything between <!-- name:start --> and <!-- name:end -->."""
    for name, table in tables().items():
        pattern = rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)"
        text = re.sub(pattern, lambda m: f"{m[1]}{table}\n{m[2]}", text, flags=re.DOTALL)
    return text


def main():
    for page in (ROOT / "README.md", ROOT / "docs" / "05-evaluation.md"):
        page.write_text(fill(page.read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()
