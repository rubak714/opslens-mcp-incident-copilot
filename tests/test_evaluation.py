import asyncio
from datetime import UTC, datetime

import pytest
from mcp import Client

from opslens import baseline, checks, client, evaluation
from opslens.fixtures import load_incidents
from opslens.schemas import Answer, Investigation, ToolCall
from opslens.server import mcp


def run_with(cause="dns", cited=(), calls=()):
    answer = Answer(cited_ids=list(cited), explanation="", cause=cause, missing=[], next_step="")
    return Investigation(
        incident_id="X",
        method="agent",
        model="scripted",
        started_at=datetime.now(UTC),
        seconds=1,
        calls=list(calls),
        answer=answer,
        error=None,
    )


def test_the_fixed_rules_on_the_six_drafts():
    async def judge_all():
        async with Client(mcp) as connection:
            return [
                baseline.judge(await client.collect(connection, incident)).cause
                for incident in load_incidents().values()
            ]

    causes = asyncio.run(judge_all())
    # The last one is a contradiction. The rules do not notice it, but they also find no cause.
    assert causes == ["dns", "certificate", "dependency", "cpu", "unknown", "unknown"]


def test_one_id_from_each_group_is_needed():
    expected = {"cause": "unknown", "deciding": [["A", "B"], ["C"]]}
    assert evaluation.cites_deciding_evidence(run_with(cited=["B", "C"]), expected)
    assert not evaluation.cites_deciding_evidence(run_with(cited=["A", "B"]), expected)


def test_a_run_without_an_answer_counts_as_wrong():
    broken = run_with().model_copy(update={"answer": None, "error": "no answer"})
    answers = {
        "X": {"cause": "dns", "deciding": [["A"]]},
        "Y": {"cause": "unknown", "deciding": []},
    }
    summary = evaluation.summarise({"X": broken, "Y": run_with("unknown")}, answers)
    assert summary["Right cause"] == "1 of 2"
    assert summary["Cites the deciding evidence"] == "0 of 1"
    assert summary["No usable answer"] == "1"


def test_all_ids_of_a_result_are_collected():
    result = {"evidence_id": "LIST", "alerts": [{"evidence_id": "ONE"}, {"evidence_id": "TWO"}]}
    calls = [
        ToolCall(tool="get_recent_alerts", arguments={}, result=result),
        ToolCall(tool="get_runbook", arguments={}, result={"sections": [{"citation": "RB@v1#1"}]}),
        ToolCall(tool="get_dns_check", arguments={}, error="refused"),
    ]
    assert checks.collected_ids(calls) == {"LIST", "ONE", "TWO", "RB@v1#1"}


def still_open(cited, collected):
    raise NotImplementedError


@pytest.mark.parametrize(
    "check, state",
    [(still_open, "open"), (lambda *_: True, "passed"), (lambda *_: False, "failed")],
)
def test_the_state_of_the_citation_check_is_never_hidden(monkeypatch, check, state):
    monkeypatch.setattr(checks, "valid_citations", check)
    assert checks.citation_state(run_with()) == state
