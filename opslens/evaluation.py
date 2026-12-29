"""Compares recorded investigations with the answer key.

"It looks good" is not a result. So the AI and the fixed rules take the same exam, and I count.
"""

import json
from pathlib import Path
from statistics import median

from pydantic import TypeAdapter

from opslens.checks import citation_state
from opslens.fixtures import EVALS
from opslens.schemas import Investigation

RESULTS = EVALS / "results"


def load_answers() -> dict[str, dict]:
    answers = json.loads((EVALS / "answers.json").read_text(encoding="utf-8"))
    return {answer["incident_id"]: answer for answer in answers}


def load_runs(file: Path) -> dict[str, Investigation]:
    if not file.exists():
        return {}
    text = file.read_text(encoding="utf-8")
    runs = TypeAdapter(list[Investigation]).validate_json(text)
    return {run.incident_id: run for run in runs}


def save_runs(file: Path, runs: dict[str, Investigation]) -> None:
    file.parent.mkdir(exist_ok=True)
    text = json.dumps([run.model_dump(mode="json") for run in runs.values()], indent=2)
    file.write_text(text + "\n", encoding="utf-8")


def right_cause(run: Investigation, expected: dict) -> bool:
    return run.answer is not None and run.answer.cause == expected["cause"]


def cites_deciding_evidence(run: Investigation, expected: dict) -> bool:
    """From each group of the answer key, at least one ID must be cited."""
    if run.answer is None:
        return False
    return all(any(i in run.answer.cited_ids for i in group) for group in expected["deciding"])


def summarise(runs: dict[str, Investigation], answers: dict[str, dict]) -> dict[str, str]:
    """Count everything. Each number keeps the total it belongs to."""
    pairs = [(run, answers[incident_id]) for incident_id, run in runs.items()]
    with_evidence = [(r, a) for r, a in pairs if a["deciding"]]
    # I count the unclear cases separately. An AI that always guesses can look good in the total and
    # still be dangerous when nobody can know the answer.
    clear = [(r, a) for r, a in pairs if a["cause"] != "unknown"]
    unclear = [(r, a) for r, a in pairs if a["cause"] == "unknown"]
    states = [citation_state(run) for run in runs.values()]
    calls = [call for run in runs.values() for call in run.calls]
    evidence = sum(cites_deciding_evidence(r, a) for r, a in with_evidence)
    return {
        "Right cause": f"{sum(right_cause(r, a) for r, a in pairs)} of {len(pairs)}",
        "… when the cause is clear": f"{sum(right_cause(r, a) for r, a in clear)} of {len(clear)}",
        "… when 'unknown' is right": (
            f"{sum(right_cause(r, a) for r, a in unclear)} of {len(unclear)}"
        ),
        "Cites the deciding evidence": f"{evidence} of {len(with_evidence)}",
        "Citation check": (
            "open, not written yet"
            if "open" in states
            else f"{states.count('passed')} of {len(states)} passed"
        ),
        "No usable answer": str(sum(run.answer is None for run in runs.values())),
        "Tool requests stopped by OpsLens": f"{sum(c.blocked for c in calls)} of {len(calls)}",
        "Tool calls for one incident (median)": f"{median(len(r.calls) for r in runs.values()):g}",
        "Time for one incident (median)": f"{median(r.seconds for r in runs.values()):.2g} s",
    }
