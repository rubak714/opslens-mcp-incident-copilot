"""Asks the runbook search 16 questions with known answers and counts the hits.

Run it from the main folder: python -m scripts.check_search
"""

import json

from opslens.fixtures import DATA
from opslens.runbooks import load_runbooks, search


def main():
    questions = json.loads((DATA / "search_questions.json").read_text(encoding="utf-8"))
    runbooks = load_runbooks()
    counts = {"first": 0, "top 3": 0, "declined": 0}
    for item in questions:
        found = [match.runbook_id for match in search(item["question"], runbooks).matches]
        expected = item["runbook_id"]
        if expected is None:
            counts["declined"] += not found
            right = not found
        else:
            counts["first"] += found[:1] == [expected]
            counts["top 3"] += expected in found
            right = found[:1] == [expected]
        mark = "ok  " if right else "MISS"
        print(
            f"{mark} {item['question']}\n     expected {expected}, found {found or 'no evidence'}"
        )
    covered = sum(item["runbook_id"] is not None for item in questions)
    print(f"\nRight runbook first:    {counts['first']} of {covered}")
    print(f"Right runbook in top 3: {counts['top 3']} of {covered}")
    print(f"Said 'no evidence':     {counts['declined']} of {len(questions) - covered}")


if __name__ == "__main__":
    main()
