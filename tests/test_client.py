import asyncio
import sys

import pytest
from mcp import Client
from mcp.server import MCPServer

from opslens import checks, client
from opslens.schemas import Incident
from opslens.server import mcp


def incident(**changes):
    # Not one of the drafts in data/, so that rewriting those does not break these tests.
    fields = {
        "incident_id": "INC-TEST",
        "draft": False,
        "title": "Portal unavailable",
        "description": "The browser says the server cannot be found",
        "service_id": "payroll-portal",
        "people_affected": 5,
        "work_blocked": True,
    }
    return Incident(**fields | changes)


def collect(incident, server=mcp):
    async def run():
        async with Client(server) as connection:
            return await client.collect(connection, incident)

    return asyncio.run(run())


def test_it_works_with_a_server_in_a_second_process():
    calls = collect(incident(), client.server())
    assert [call.tool for call in calls] == [
        "get_service_status",
        "get_recent_alerts",
        "get_dependency_status",
        "get_dns_check",
        "search_runbooks",
        "get_runbook",
    ]
    assert all(call.error is None for call in calls)


def test_a_report_without_a_service_is_not_filled_with_a_guess():
    vague = incident(service_id=None, people_affected=None, work_blocked=None)
    calls = collect(vague)
    assert [call.tool for call in calls] == ["search_runbooks", "get_runbook"]
    text = client.report(vague, calls)
    assert "Not in the report: service_id, people_affected, work_blocked" in text


def test_without_a_fitting_runbook_it_says_so_and_cites_none():
    printer = incident(title="Printer", description="Paper jam on the second floor")
    text = client.report(printer, collect(printer))
    assert "NO EVIDENCE" in text
    assert "@v" not in text


def test_contradicting_observations_are_both_shown():
    share = incident(service_id="file-share")
    text = client.report(share, collect(share))
    assert "[EV-FILES-STATUS] up" in text
    assert "[EV-FILES-ALERT-1] critical" in text


def test_no_alerts_is_shown_as_an_observation():
    sign_in = incident(service_id="staff-sign-in")
    assert "[EV-SIGNIN-ALERTS] no alerts" in client.report(sign_in, collect(sign_in))


def test_an_unknown_service_is_reported_and_the_rest_goes_on():
    wrong = incident(service_id="coffee-machine")
    calls = collect(wrong)
    assert "Unknown service_id" in calls[0].error
    assert calls[-1].tool == "get_runbook"
    assert "no answer" in client.report(wrong, calls)


def test_a_server_that_hangs_ends_in_a_timeout(monkeypatch):
    slow = MCPServer("slow")

    @slow.tool()
    async def get_service_status(service_id: str) -> str:
        await asyncio.sleep(30)

    async def run():
        async with Client(slow) as connection:
            return await client.call_tool(connection, "get_service_status", {"service_id": "x"})

    monkeypatch.setattr(client, "TIMEOUT_SECONDS", 0.1)
    call = asyncio.run(run())
    assert call.result is None
    assert "timed out" in call.error.lower()


def test_the_open_severity_rule_is_shown_as_open(monkeypatch):
    def still_open(incident, status):
        raise NotImplementedError

    monkeypatch.setattr(checks, "severity", still_open)
    assert "Severity: not decided" in client.report(incident(), [])


def test_a_finished_severity_rule_gets_the_report_and_the_status(monkeypatch):
    def rule(incident, status):
        return f"level for {incident.incident_id} with state {status.state}"

    monkeypatch.setattr(checks, "severity", rule)
    text = client.report(incident(), collect(incident()))
    assert "Severity: level for INC-TEST with state down" in text


def test_the_command_line_ends_with_an_error_code_when_a_tool_refuses(monkeypatch, capsys):
    arguments = ["client", "call", "get_dns_check", "host=github.com"]
    monkeypatch.setattr(sys, "argv", arguments)
    assert client.main() == 1
    assert "Unknown host" in capsys.readouterr().out


def test_the_command_line_refuses_an_unknown_incident(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["client", "incident", "INC-999"])
    with pytest.raises(SystemExit):
        client.main()
