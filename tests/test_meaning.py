import pytest

from opslens import meaning, model
from opslens.runbooks import load_runbooks
from scripts.compare_search import choose_limit


def test_similarity_compares_the_direction_and_not_the_length():
    assert meaning.similarity([1, 0], [5, 0]) == pytest.approx(1)
    assert meaning.similarity([1, 0], [0, 3]) == pytest.approx(0)


def test_the_closest_current_runbook_wins(monkeypatch):
    # Toy numbers instead of a model: only texts about a VPN point to the right.
    def request(path, body):
        return {"embeddings": [[1, 0] if "VPN" in text else [0, 1] for text in body["input"]]}

    monkeypatch.setattr(model, "request", request)
    ((runbook, score),) = meaning.rank(["The VPN is slow"], load_runbooks())
    assert (runbook, score) == ("RB-VPN-01", 1)


def test_the_limit_separates_fitting_and_other_questions():
    old = [{"runbook_id": "A"}, {"runbook_id": "B"}, {"runbook_id": None}]
    assert choose_limit(old, [("A", 0.9), ("B", 0.8), ("A", 0.4)]) == pytest.approx(0.6)
