"""Tests for the two safety rules: severity() and valid_citations().

A test is a small question with a known answer. If somebody changes a rule by accident, one of these
questions gets a wrong answer, and I see it before anybody else does.
"""

from datetime import UTC, datetime

import pytest

from opslens.evidence import valid_citations
from opslens.fixtures import load_incidents
from opslens.schemas import Incident, ServiceStatus
from opslens.severity import severity


def report(people, blocked) -> Incident:
    """Make a small report. Only the two facts that the rule reads are different each time."""
    return Incident(
        incident_id="INC-TEST",
        draft=True,
        title="Something is wrong",
        description="It does not work.",
        service_id="some-service",
        people_affected=people,
        work_blocked=blocked,
    )


def service(state) -> ServiceStatus:
    """Make a status with the state that a test needs."""
    now = datetime(2026, 12, 29, tzinfo=UTC)
    return ServiceStatus(
        evidence_id="EV-1", observed_at=now, host="some.example", state=state, detail=""
    )


# Each line is one question: people, work blocked, state of the service, expected level.
# I test 49 and 50, because mistakes like to hide exactly at the border.
@pytest.mark.parametrize(
    "people, blocked, state, level",
    [
        (50, True, "down", "critical"),
        (49, True, "down", "high"),
        (1, False, "down", "high"),
        (50, False, "degraded", "medium"),
        (49, False, "degraded", "low"),
    ],
)
def test_the_level_follows_from_the_facts(people, blocked, state, level):
    assert severity(report(people, blocked), service(state)) == level


def test_a_missing_answer_is_never_read_as_no_problem():
    assert severity(report(None, None), None) == "ask first"
    # Blocked work counts, also when nobody knows how many people it is.
    assert severity(report(None, True), None) == "high"


def test_the_person_wins_against_a_green_light():
    assert severity(report(120, True), service("up")) == "critical"


def test_the_rule_works_for_all_six_example_incidents():
    levels = {i: severity(incident, None) for i, incident in load_incidents().items()}
    assert levels == {
        "INC-001": "critical",  # 120 people cannot open the payroll page
        "INC-002": "medium",  # 300 people see a warning, but they can work
        "INC-003": "high",  # 45 people cannot send orders
        "INC-004": "low",  # 12 people wait longer for a report
        "INC-005": "ask first",  # the report says almost nothing
        "INC-006": "low",  # nobody is blocked
    }


def test_real_sources_pass():
    assert valid_citations(["EV-1", "EV-2"], {"EV-1", "EV-2", "EV-3"})


def test_one_invented_source_is_enough_to_fail():
    assert not valid_citations(["EV-1", "EV-INVENTED"], {"EV-1", "EV-2"})


def test_an_answer_without_a_source_does_not_get_a_green_tick():
    assert not valid_citations([], {"EV-1"})


def test_an_id_has_to_be_copied_exactly():
    assert not valid_citations(["ev-1"], {"EV-1"})
