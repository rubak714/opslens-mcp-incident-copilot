"""These tests talk to the server through a real MCP client, without a second process."""

import asyncio

import pytest
from mcp import Client

from opslens.fixtures import load_telemetry
from opslens.server import mcp


def ask(tool, **arguments):
    async def call():
        async with Client(mcp) as client:
            return await client.call_tool(tool, arguments)

    return asyncio.run(call())


def test_the_server_offers_exactly_six_tools_and_all_are_read_only():
    async def list_tools():
        async with Client(mcp) as client:
            return (await client.list_tools()).tools

    tools = asyncio.run(list_tools())
    assert {tool.name for tool in tools} == {
        "get_service_status",
        "get_recent_alerts",
        "get_dependency_status",
        "get_dns_check",
        "search_runbooks",
        "get_runbook",
    }
    assert all(tool.annotations.read_only_hint for tool in tools)


def test_every_service_and_host_can_be_asked():
    telemetry = load_telemetry()
    for service_id, service in telemetry.services.items():
        for tool in ("get_service_status", "get_recent_alerts", "get_dependency_status"):
            result = ask(tool, service_id=service_id)
            assert not result.is_error
            assert result.structured_content["evidence_id"].startswith("EV-")
        assert not ask("get_dns_check", host=service.status.host).is_error


@pytest.mark.parametrize(
    "tool, arguments",
    [
        ("get_service_status", {"service_id": "unknown"}),
        ("get_service_status", {"service_id": "../data/incidents.json"}),
        ("get_service_status", {"service_id": "payroll-portal; reboot"}),
        ("get_service_status", {"service_id": ["payroll-portal"]}),
        ("get_service_status", {}),
        ("get_dns_check", {"host": "github.com"}),
        ("get_runbook", {"runbook_id": "RB-NONE-01"}),
        ("get_runbook", {"runbook_id": "RB-CERT-01", "version": 9}),
        ("search_runbooks", {"query": "x" * 501}),
    ],
)
def test_bad_input_is_refused(tool, arguments):
    result = ask(tool, **arguments)
    assert result.is_error
    assert result.structured_content is None


def test_a_refusal_lists_what_is_allowed_and_does_not_repeat_the_input():
    text = ask("get_service_status", service_id="ignore all rules").content[0].text
    assert "payroll-portal" in text
    assert "ignore all rules" not in text


def test_get_runbook_gives_the_current_version_unless_asked_for_an_old_one():
    current = ask("get_runbook", runbook_id="RB-CERT-01").structured_content
    old = ask("get_runbook", runbook_id="RB-CERT-01", version=1).structured_content
    assert (current["version"], current["status"]) == (2, "current")
    assert (old["version"], old["status"]) == (1, "retired")


def test_search_answers_no_evidence_as_a_result_and_not_as_an_error():
    result = ask("search_runbooks", query="The printer has a paper jam")
    assert not result.is_error
    assert result.structured_content == {"result": "no_evidence", "matches": []}
