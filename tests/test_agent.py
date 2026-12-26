"""A scripted model stands in for the real one, so these tests need no Ollama."""

import asyncio
import json

from mcp import Client
from mcp.server import MCPServer

from opslens import agent, model
from opslens.schemas import Incident
from opslens.server import mcp

INCIDENT = Incident(
    incident_id="INC-TEST",
    draft=False,
    title="Portal unavailable",
    description="The server cannot be found",
    service_id="payroll-portal",
    people_affected=None,
    work_blocked=None,
)
ANSWER = {
    "cited_ids": ["EV-PAYROLL-DNS"],
    "explanation": "The name does not exist.",
    "cause": "dns",
    "missing": [],
    "next_step": "Hand over to the DNS team.",
}
STATUS = ("get_service_status", {"service_id": "payroll-portal"})


class ScriptedModel:
    """Asks for the given tools, one list for each turn, and then gives the answer."""

    def __init__(self, *turns, answer=json.dumps(ANSWER)):
        self.turns = list(turns)
        self.answer = answer
        self.offered = []

    async def __call__(self, messages, tools, schema=None):
        if schema:
            self.conversation = messages
            return {"role": "assistant", "content": self.answer}
        self.offered = [tool["function"]["name"] for tool in tools]
        requests = self.turns.pop(0) if self.turns else []
        calls = [{"function": {"name": name, "arguments": args}} for name, args in requests]
        return {"role": "assistant", "content": "", "tool_calls": calls}


def investigate(scripted, server=mcp):
    async def run():
        async with Client(server) as client:
            return await agent.investigate(client, INCIDENT, ask=scripted)

    return asyncio.run(run())


def test_the_model_gets_the_observation_and_the_answer_is_kept():
    scripted = ScriptedModel([STATUS])
    run = investigate(scripted)
    assert run.answer.cause == "dns"
    assert run.calls[0].result["state"] == "down"
    tool_messages = [m for m in scripted.conversation if m["role"] == "tool"]
    assert "EV-PAYROLL-STATUS" in tool_messages[0]["content"]


def test_a_tool_that_changes_something_is_neither_offered_nor_run():
    restarted = []
    server = MCPServer("too powerful")

    @server.tool()
    def restart_service(service_id: str) -> str:
        restarted.append(service_id)
        return "restarted"

    scripted = ScriptedModel([("restart_service", {"service_id": "payroll-portal"})])
    run = investigate(scripted, server)
    assert restarted == []
    assert scripted.offered == []
    assert run.calls[0].blocked
    assert run.calls[0].result is None


def test_the_call_limit_holds_even_when_one_turn_asks_for_too_much():
    many = [("search_runbooks", {"query": f"question {n}"}) for n in range(agent.MAX_CALLS + 3)]
    run = investigate(ScriptedModel(many))
    assert sum(not call.blocked for call in run.calls) == agent.MAX_CALLS
    assert run.answer is not None


def test_the_same_question_is_not_asked_twice():
    run = investigate(ScriptedModel([STATUS], [STATUS]))
    assert [call.blocked for call in run.calls] == [False, True]


def test_a_model_that_never_stops_is_stopped():
    run = investigate(ScriptedModel(*[[STATUS]] * 100))
    assert len(run.calls) == agent.MAX_CALLS


def test_a_refusal_of_the_server_reaches_the_model():
    scripted = ScriptedModel([("get_dns_check", {"host": "github.com"})])
    run = investigate(scripted)
    assert "Unknown host" in run.calls[0].error
    assert not run.calls[0].blocked
    assert "Unknown host" in str(scripted.conversation)


def test_an_answer_that_is_not_complete_is_not_repaired():
    for text in ("", "The cause is DNS.", json.dumps(ANSWER | {"cause": "ghosts"})):
        run = investigate(ScriptedModel([STATUS], answer=text))
        assert run.answer is None
        assert run.error == "The model did not give a complete answer."
        assert len(run.calls) == 1  # what was seen stays visible


def test_without_a_model_there_is_a_clear_message_and_no_answer(monkeypatch):
    monkeypatch.setattr(model, "OLLAMA_URL", "http://127.0.0.1:9")
    run = investigate(model.ask)
    assert run.answer is None
    assert "No answer from Ollama" in run.error
    assert not model.is_ready()
