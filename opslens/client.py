"""The MCP client: starts the server as a second process and asks it over stdin and stdout.

It collects evidence in a fixed order. It has no model and draws no conclusion.
"""

import argparse
import asyncio
import json
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path

from mcp import Client, MCPError, StdioServerParameters

from opslens.fixtures import load_incidents
from opslens.schemas import Incident, ServiceStatus
from opslens.severity import severity

SERVER = StdioServerParameters(
    command=sys.executable, args=["-m", "opslens.server"], cwd=Path(__file__).parent.parent
)
TIMEOUT_SECONDS = 10


@dataclass
class Call:
    """One tool call. Either result or error is set."""

    tool: str
    arguments: dict
    result: dict | None = None
    error: str | None = None


async def call_tool(client: Client, tool: str, arguments: dict) -> Call:
    try:
        answer = await client.call_tool(tool, arguments, read_timeout_seconds=TIMEOUT_SECONDS)
    except MCPError as error:  # for example a timeout
        return Call(tool, arguments, error=str(error))
    if answer.is_error:
        return Call(tool, arguments, error=answer.content[0].text)
    return Call(tool, arguments, result=answer.structured_content)


async def collect(client: Client, incident: Incident) -> list[Call]:
    """Ask everything that is known about the reported service, then look for a runbook."""
    calls = []

    async def ask(tool: str, **arguments) -> dict | None:
        calls.append(await call_tool(client, tool, arguments))
        return calls[-1].result

    if incident.service_id:
        status = await ask("get_service_status", service_id=incident.service_id)
        await ask("get_recent_alerts", service_id=incident.service_id)
        await ask("get_dependency_status", service_id=incident.service_id)
        if status:
            await ask("get_dns_check", host=status["host"])
    found = await ask("search_runbooks", query=f"{incident.title} {incident.description}")
    if found and found["matches"]:
        await ask("get_runbook", runbook_id=found["matches"][0]["runbook_id"])
    return calls


def describe(call: Call) -> list[str]:
    """Turn one answer into lines that begin with the ID of what was seen."""
    r = call.result
    if call.error:
        return [f"no answer: {call.error}"]
    if call.tool == "get_service_status":
        return [f"[{r['evidence_id']}] {r['state']}: {r['detail']}"]
    if call.tool == "get_recent_alerts":
        lines = [f"[{a['evidence_id']}] {a['level']}: {a['message']}" for a in r["alerts"]]
        return lines or [f"[{r['evidence_id']}] no alerts"]
    if call.tool == "get_dependency_status":
        parts = [f"{d['name']} {d['state']}: {d['detail']}" for d in r["dependencies"]]
        return [f"[{r['evidence_id']}] {part}" for part in parts]
    if call.tool == "get_dns_check":
        return [f"[{r['evidence_id']}] {r['result']} {' '.join(r['addresses'])}".rstrip()]
    if call.tool == "search_runbooks":
        return [
            f"{m['runbook_id']} v{m['version']}, shared words: {', '.join(m['matched_words'])}"
            for m in r["matches"]
        ] or ["NO EVIDENCE: no runbook fits this description"]
    lines = []
    for section in r["sections"][1:]:  # the first one repeats the symptoms
        lines.append(f"[{section['citation']}] {section['heading']}")
        lines += [f"  {line}" for line in section["text"].splitlines()]
    return lines


def report(incident: Incident, calls: list[Call]) -> str:
    draft = " (draft)" if incident.draft else ""
    lines = [f"{incident.incident_id}{draft}: {incident.title}", incident.description, ""]
    for number, call in enumerate(calls, 1):
        arguments = ", ".join(f"{key}={value}" for key, value in call.arguments.items())
        lines.append(f"{number}. {call.tool}({textwrap.shorten(arguments, 60)})")
        lines += [f"     {line}" for line in describe(call)]

    names = ("service_id", "people_affected", "work_blocked")
    missing = [name for name in names if getattr(incident, name) is None]
    lines += ["", f"Not in the report: {', '.join(missing) or 'nothing'}"]

    seen = [c.result for c in calls if c.tool == "get_service_status" and c.result]
    status = ServiceStatus.model_validate(seen[0]) if seen else None
    try:
        lines.append(f"Severity: {severity(incident, status)}")
    except NotImplementedError:
        lines.append("Severity: not decided, the rule is still open")
    lines.append("Cause: not decided, this version only collects evidence")
    return "\n".join(lines)


async def run(options) -> int:
    async with Client(SERVER) as client:
        if options.command == "tools":
            for tool in (await client.list_tools()).tools:
                inputs = ", ".join(tool.input_schema["properties"])
                print(f"{tool.name}({inputs})\n     {tool.description}")
        elif options.command == "call":
            call = await call_tool(client, options.tool, dict(options.arguments))
            print(call.error or json.dumps(call.result, indent=2))
            return 1 if call.error else 0
        else:
            incident = load_incidents()[options.incident_id]
            print(report(incident, await collect(client, incident)))
    return 0


def argument(text: str) -> tuple[str, str]:
    name, equals, value = text.partition("=")
    if not equals:
        raise argparse.ArgumentTypeError("write it as name=value")
    return name, value


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m opslens.client", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("tools", help="show what the server offers")
    call = commands.add_parser("call", help="call one tool")
    call.add_argument("tool")
    call.add_argument("arguments", nargs="*", type=argument, metavar="name=value")
    incident = commands.add_parser("incident", help="collect the evidence for one incident")
    incident.add_argument("incident_id", choices=load_incidents())
    return asyncio.run(run(parser.parse_args()))


if __name__ == "__main__":
    sys.exit(main())
