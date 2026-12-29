"""Does an answer only cite what was really seen?

The business problem: an AI can write a source that does not exist, and it sounds just as sure as a
real one. Then a team follows a wrong lead while everybody is waiting.

I use a plain check and no second AI, because "is this ID in the list?" has one right answer.
"""


def valid_citations(cited_ids: list[str], collected_ids: set[str]) -> bool:
    """Return True only if there is a cited ID, and every cited ID was really seen."""
    # An answer without a source proves nothing, so it must not get a green tick. I need this line,
    # because all() below says True for an empty list: there is no wrong ID in it.
    if not cited_ids:
        return False

    # One invented ID is enough to say no. I compare the text exactly, so "ev-1" is not "EV-1". The
    # model should copy an ID and not write it from memory.
    return all(cited_id in collected_ids for cited_id in cited_ids)
