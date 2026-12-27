"""Does a search by meaning find more runbooks than the word search?

The limit for "no evidence" is chosen on the 16 old questions and measured on the 26 new ones.
Needs Ollama with nomic-embed-text: python -m scripts.compare_search
"""

import json

from opslens.evaluation import RESULTS
from opslens.fixtures import DATA, EVALS
from opslens.meaning import EMBEDDING_MODEL, rank
from opslens.runbooks import load_runbooks, search


def choose_limit(old: list[dict], best: list[tuple[str, float]]) -> float:
    """Try the middle between every two neighbouring scores and keep the best one."""
    scores = sorted(score for _, score in best)
    limits = [(a + b) / 2 for a, b in zip(scores, scores[1:])]

    def right(limit: float) -> int:
        found = [runbook if score >= limit else None for runbook, score in best]
        return sum(f == item["runbook_id"] for f, item in zip(found, old))

    return max(limits, key=right)


def main():
    old, new = (
        json.loads((folder / "search_questions.json").read_text(encoding="utf-8"))
        for folder in (DATA, EVALS)
    )
    runbooks = load_runbooks()
    limit = choose_limit(old, rank([item["question"] for item in old], runbooks))
    answers = []
    for item, (runbook, score) in zip(new, rank([item["question"] for item in new], runbooks)):
        matches = search(item["question"], runbooks).matches
        answers.append(
            item
            | {
                "words": matches[0].runbook_id if matches else None,
                "meaning": runbook if score >= limit else None,
                "nearest": runbook,  # what it would say without the limit
                "closeness": round(score, 3),
            }
        )
    result = {"model": EMBEDDING_MODEL, "limit": round(limit, 3), "answers": answers}
    text = json.dumps(result, indent=2) + "\n"
    (RESULTS / "search.json").write_text(text, encoding="utf-8")
    for method in ("words", "meaning"):
        right = sum(answer[method] == answer["runbook_id"] for answer in answers)
        print(f"{method}: {right} of {len(answers)} right")


if __name__ == "__main__":
    main()
