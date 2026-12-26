"""Does a statement only cite what was really seen? Reserved for Rubaiya, still open.

What to decide, and how to test it: docs/03-my-contribution.md
"""


def valid_citations(cited_ids: list[str], collected_ids: set[str]) -> bool:
    """Compare the IDs that an answer cites with the IDs that the tools returned."""
    raise NotImplementedError("The evidence check is still open")
