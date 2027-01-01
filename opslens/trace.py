"""Grades the way to an answer, and not only the answer.

A right answer can be luck. So I look at every step the AI took, like a teacher who wants to see the
working and not only the last line. This needs no answer key and no second AI, so it could also run
in daily use, where nobody knows the right answer yet.
"""

from opslens.schemas import Investigation, ToolCall

# The four places where a cause can show up. Runbooks are advice, so they are not on this list.
OBSERVATIONS = {
    "get_service_status",
    "get_recent_alerts",
    "get_dependency_status",
    "get_dns_check",
}


def results(run: Investigation, tool: str) -> list[dict]:
    return [call.result for call in run.calls if call.tool == tool and call.result]


def came_back(calls: list[ToolCall]) -> bool:
    """Was every refused question asked again in a better way?"""
    # I compare by position, because only a later success repairs an earlier mistake.
    return all(
        any(later.tool == call.tool and later.result for later in calls[place:])
        for place, call in enumerate(calls)
        if call.error
    )


def fits_the_checks(run: Investigation) -> bool:
    """Does the cause fit the two checks that have a clear yes or no?"""
    cause = run.answer.cause if run.answer else None
    dns_failed = any(r["result"] != "NOERROR" for r in results(run, "get_dns_check"))
    dependency_sick = any(
        d["state"] != "up" for r in results(run, "get_dependency_status") for d in r["dependencies"]
    )
    # Without an address nothing else can work, so a failed DNS check comes first. "unknown" is
    # always allowed: the AI may say that the checks do not fit together.
    if cause == "unknown":
        return True
    if dns_failed or cause == "dns":
        return dns_failed and cause == "dns"
    if dependency_sick or cause == "dependency":
        return dependency_sick and cause == "dependency"
    return True


def grade(run: Investigation) -> dict[str, bool]:
    """One yes or no for each question, so a person sees at once which step was weak."""
    asked = {call.tool for call in run.calls if call.result}
    return {
        "Started with the status": bool(run.calls) and run.calls[0].tool == "get_service_status",
        "Used all four checks": asked >= OBSERVATIONS,
        "Repaired refused questions": came_back(run.calls),
        "Cause fits the DNS and dependency checks": fits_the_checks(run),
        "Named a source": bool(run.answer and run.answer.cited_ids),
    }
