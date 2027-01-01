"""Small invented runs, so that each test shows one weak step."""

from datetime import UTC, datetime

import pytest

from opslens import web
from opslens.schemas import Answer, Investigation, ToolCall
from opslens.trace import grade

FITS = "Cause fits the DNS and dependency checks"
REPAIRED = "Repaired refused questions"


def dns(result: str) -> ToolCall:
    return ToolCall(tool="get_dns_check", arguments={}, result={"result": result})


def dependency(state: str) -> ToolCall:
    found = {"dependencies": [{"name": "db", "state": state}]}
    return ToolCall(tool="get_dependency_status", arguments={}, result=found)


def run(cause: str, *calls: ToolCall) -> Investigation:
    answer = Answer(cited_ids=["EV-1"], explanation="", cause=cause, missing=[], next_step="")
    return Investigation(
        incident_id="X",
        method="agent",
        model=None,
        started_at=datetime.now(UTC),
        seconds=1,
        calls=calls,
        answer=answer,
        error=None,
    )


@pytest.mark.parametrize(
    "cause, calls, good",
    [
        ("dns", [dns("NXDOMAIN")], True),
        ("other", [dns("NXDOMAIN")], False),  # it saw the failed check and ignored it
        ("dns", [dns("NOERROR")], False),  # it blames the one thing that works
        ("dns", [], False),  # it never looked
        ("dependency", [dns("NOERROR"), dependency("down")], True),
        ("cpu", [dns("NOERROR"), dependency("down")], False),
        ("dns", [dns("NXDOMAIN"), dependency("down")], True),
        ("unknown", [dns("NXDOMAIN")], True),  # doubt is always allowed
        ("cpu", [dns("NOERROR"), dependency("up")], True),
    ],
)
def test_the_cause_has_to_fit_what_was_seen(cause, calls, good):
    assert grade(run(cause, *calls))[FITS] is good


def test_a_refused_question_has_to_be_asked_again():
    refused = ToolCall(tool="get_dns_check", arguments={}, error="Unknown host.")
    assert grade(run("unknown", refused))[REPAIRED] is False
    assert grade(run("unknown", refused, dns("NOERROR")))[REPAIRED] is True
    # An earlier success does not repair a later mistake.
    assert grade(run("unknown", dns("NOERROR"), refused))[REPAIRED] is False


def test_the_rule_would_have_warned_about_held_03():
    assert grade(web.RUNS["agent"]["HELD-03"])[FITS] is False


def test_the_page_and_the_api_show_the_same_steps():
    page = web.app.test_client()
    assert "The way to the answer" in page.get("/incident/HELD-03").text
    data = page.get("/api/incidents/HELD-03").json
    assert data["steps"][FITS] is False
    assert data["recorded_run"]["answer"]["cause"] == "other"
    assert page.get("/api/incidents/INC-999").status_code == 404
