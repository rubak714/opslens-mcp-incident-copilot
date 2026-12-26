"""Runs the two checks that are reserved for Rubaiya, and says openly when they do not exist yet."""

from opslens.evidence import valid_citations
from opslens.schemas import Incident, Investigation, ServiceStatus, ToolCall
from opslens.severity import severity

OPEN = "open"


def collected_ids(calls: list[ToolCall]) -> set[str]:
    """Find every evidence ID and every runbook citation in the tool results."""

    def find(value) -> set[str]:
        if isinstance(value, dict):
            own = {value[key] for key in ("evidence_id", "citation") if key in value}
            return own.union(*(find(item) for item in value.values()))
        if isinstance(value, list):
            return set().union(*(find(item) for item in value))
        return set()

    return find([call.result for call in calls])


def citation_state(investigation: Investigation) -> str:
    """Return "passed", "failed", or "open" while the check is not written."""
    if investigation.answer is None:
        return OPEN
    try:
        seen = collected_ids(investigation.calls)
        return "passed" if valid_citations(investigation.answer.cited_ids, seen) else "failed"
    except NotImplementedError:
        return OPEN


def severity_level(incident: Incident, calls: list[ToolCall]) -> str:
    """Return the level, or "open" while the rule is not written."""
    seen = [c.result for c in calls if c.tool == "get_service_status" and c.result]
    status = ServiceStatus.model_validate(seen[0]) if seen else None
    try:
        return severity(incident, status)
    except NotImplementedError:
        return OPEN
