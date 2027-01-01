"""Writes the numbers of the recorded runs into the README and docs/05-evaluation.md.

Run it after scripts.evaluate: python -m scripts.report
"""

import json
import re
from typing import get_args

from opslens.evaluation import (
    RESULTS,
    cites_deciding_evidence,
    load_answers,
    load_runs,
    right_cause,
    summarise,
)
from opslens.fixtures import ROOT
from opslens.schemas import Cause
from opslens.trace import grade

CAUSES = get_args(Cause)
CHART = ROOT / "docs" / "diagrams" / "results.svg"


def table(head: list[str], rows: list[list[str]]) -> str:
    """HTML instead of Markdown, because only HTML can fix the width of the columns."""
    widths = [280, 560] if len(head) == 2 else [280, 280, 280]
    lines = ["<table>", "<tr>"]
    lines += [f'<th width="{w}" align="left">{text}</th>' for w, text in zip(widths, head)]
    for row in rows:
        lines += ["</tr>", "<tr>", *(f"<td>{text}</td>" for text in row)]
    return "\n".join([*lines, "</tr>", "</table>"])


def tables() -> dict[str, str]:
    answers = load_answers()
    agent, baseline = load_runs(RESULTS / "agent.json"), load_runs(RESULTS / "baseline.json")
    left, right = summarise(agent, answers), summarise(baseline, answers)
    head = ["Question", "Agent", "Fixed rules"]

    def cell(run, expected) -> str:
        cause = run.answer.cause if run.answer else "no answer"
        if not right_cause(run, expected):
            return f"❌ {cause}"
        return f"✅ {cause}" + ("" if cites_deciding_evidence(run, expected) else ", weak evidence")

    cases = [
        [f"{i}: {expected['cause']}", cell(agent[i], expected), cell(baseline[i], expected)]
        for i, expected in answers.items()
    ]
    return {
        "summary": table(head, [[name, left[name], right[name]] for name in left]),
        "cases": table(["Incident and right cause", "Agent", "Fixed rules"], cases),
        "search": search_table(),
        "steps": steps_table(agent, answers),
    }


def steps_table(runs: dict, answers: dict) -> str:
    """Right and wrong answers apart, to see if a weak step really warns of a wrong answer."""
    right = [grade(run) for i, run in runs.items() if right_cause(run, answers[i])]
    wrong = [grade(run) for i, run in runs.items() if not right_cause(run, answers[i])]

    def count(grades: list[dict[str, bool]], question: str) -> str:
        return f"{sum(g[question] for g in grades)} of {len(grades)}"

    rows = [[q, count(right, q), count(wrong, q)] for q in right[0]]
    return table(["Step", "When the answer was right", "When the answer was wrong"], rows)


def search_table() -> str:
    answers = json.loads((RESULTS / "search.json").read_text(encoding="utf-8"))["answers"]
    covered = [answer for answer in answers if answer["runbook_id"]]
    other = [answer for answer in answers if not answer["runbook_id"]]

    def count(group: list[dict], method: str) -> str:
        return f"{sum(a[method] == a['runbook_id'] for a in group)} of {len(group)}"

    rows = [
        [name, count(covered, method), count(other, method)]
        for name, method in (("By words", "words"), ("By meaning", "meaning"))
    ]
    return table(["Search", "Finds the right runbook", "Says 'no evidence' when none fits"], rows)


def chart() -> str:
    """One box for each incident, a tick for the right cause and a cross for a wrong one."""
    answers = load_answers()
    incidents = sorted(answers, key=lambda i: (CAUSES.index(answers[i]["cause"]), i))
    parts, x = [], 170
    position = {}
    for cause in CAUSES:
        group = [i for i in incidents if answers[i]["cause"] == cause]
        middle = x + (len(group) * 38 - 6) / 2
        parts.append(f'<text x="{middle}" y="46" text-anchor="middle">{cause}</text>')
        for i in group:
            position[i] = x
            x += 38
        x += 14
    for y, name, method in ((66, "Agent", "agent"), (116, "Fixed rules", "baseline")):
        runs = load_runs(RESULTS / f"{method}.json")
        right = {i: right_cause(runs[i], answers[i]) for i in incidents}
        parts.append(f'<text x="24" y="{y + 22}" font-weight="700">{name}</text>')
        for i in incidents:
            style = 'fill="#257de0"' if right[i] else 'fill="#fff" stroke="#b45309"'
            path = "l5 6 10 -12" if right[i] else "m1 -5l12 12m0 -12l-12 12"
            line = "#fff" if right[i] else "#b45309"
            left = position[i]
            parts.append(
                f"<g><title>{i}: {'right' if right[i] else 'wrong'}</title>"
                f'<rect x="{left}" y="{y}" width="32" height="32" rx="6" stroke-width="2" {style}/>'
                f'<path d="M{left + 9} {y + 16}{path}" fill="none" stroke="{line}" '
                'stroke-width="3" stroke-linecap="round"/></g>'
            )
        total = f"{sum(right.values())} of {len(right)}"
        parts.append(f'<text x="{x + 6}" y="{y + 22}" font-weight="700">{total}</text>')
    title = "Right and wrong causes for 20 incidents, for the agent and for the fixed rules"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x + 90} 170" role="img" '
        'font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="15" fill="#0f172a">\n'
        f"<title>{title}</title>\n"
        f'<rect width="{x + 90}" height="170" rx="16" fill="#f8fafc"/>\n'
        + "\n".join(parts)
        + "\n</svg>\n"
    )


def fill(text: str) -> str:
    """Replace everything between <!-- name:start --> and <!-- name:end -->."""
    for name, content in tables().items():
        pattern = rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)"
        text = re.sub(pattern, lambda m: f"{m[1]}{content}\n{m[2]}", text, flags=re.DOTALL)
    return text


def main():
    CHART.write_text(chart(), encoding="utf-8")
    for page in (ROOT / "README.md", ROOT / "docs" / "05-evaluation.md"):
        page.write_text(fill(page.read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()
