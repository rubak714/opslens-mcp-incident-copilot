"""Searches the runbooks by meaning instead of by words. An experiment, not used by the agent.

An embedding model turns a text into a list of numbers. Texts with a similar meaning get similar
lists, so "crawling" can land near "very slow".
"""

import math

from opslens import model
from opslens.schemas import Runbook

EMBEDDING_MODEL = "nomic-embed-text"


def embed(texts: list[str], purpose: str) -> list[list[float]]:
    """The model expects a word in front that says what the text is: a question or a document."""
    body = {"model": EMBEDDING_MODEL, "input": [f"{purpose}: {text}" for text in texts]}
    return model.request("/api/embed", body)["embeddings"]


def similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity: 1 means the same direction, 0 means nothing in common."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


def rank(questions: list[str], runbooks: list[Runbook]) -> list[tuple[str, float]]:
    """Return the closest current runbook for each question, and how close it is."""
    current = [r for r in runbooks if r.status == "current"]
    documents = embed([f"{r.title}. {r.sections[0].text}" for r in current], "search_document")
    best = []
    for question in embed(questions, "search_query"):
        scores = [similarity(question, document) for document in documents]
        winner = scores.index(max(scores))
        best.append((current[winner].runbook_id, max(scores)))
    return best
