"""The MCP client: starts the server as a second process and asks it over stdin and stdout.

It collects evidence in a fixed order. It has no model and draws no conclusion.
I use it to look at an incident myself, before I read what the AI says about it.
"""

import argparse
import asyncio
import json
import sys
import textwrap
from pathlib import Path

from mcp import Client, MCPError, StdioServerParameters

from opslens.checks import OPEN, severity_level
from opslens.fixtures import DATA, ROOT, load_incidents
from opslens.schemas import Incident, ToolCall


def server(folder: Path = DATA) -> StdioServerParameters:
    """How to start the server for one set of incidents."""
    return StdioServerParameters(
        command=sys.executable, args=["-m", "opslens.server", str(folder)], cwd=ROOT
    )


TIMEOUT_SECONDS = 10


async def call_tool(client: Client, tool: str, arguments: dict) -> ToolCall:
    try:
        answer = await client.call_tool(tool, arguments, read_timeout_seconds=TIMEOUT_SECONDS)
    except MCPError as error:  # for example a timeout
        return ToolCall(tool=tool, arguments=arguments, error=str(error))
    if answer.is_error:
        return ToolCall(tool=tool, arguments=arguments, error=answer.content[0].text)
    return ToolCall(tool=tool, arguments=arguments, result=answer.structured_content)


async def collect(client: Client, incident: Incident) -> list[ToolCall]:
    """Ask everything that is known about the reported service, then look for a runbook."""
    calls = []

    async def ask(tool: str, **arguments) -> dict | None:
        calls.append(await call_tool(client, tool, arguments))
        return calls[-1].result

    # Without a service name there is nothing to look up. I do not guess one.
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


def describe(call: ToolCall) -> list[str]:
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


def report(incident: Incident, calls: list[ToolCall]) -> str:
    draft = " (draft)" if incident.draft else ""
    lines = [f"{incident.incident_id}{draft}: {incident.title}", incident.description, ""]
    for number, call in enumerate(calls, 1):
        arguments = ", ".join(f"{key}={value}" for key, value in call.arguments.items())
        lines.append(f"{number}. {call.tool}({textwrap.shorten(arguments, 60)})")
        lines += [f"     {line}" for line in describe(call)]

    names = ("service_id", "people_affected", "work_blocked")
    missing = [name for name in names if getattr(incident, name) is None]
    lines += ["", f"Not in the report: {', '.join(missing) or 'nothing'}"]

    level = severity_level(incident, calls)
    lines.append(f"Severity: {'not decided, the rule is still open' if level == OPEN else level}")
    lines.append("Cause: not decided, this version only collects evidence")
    return "\n".join(lines)


async def run(options) -> int:
    async with Client(server()) as client:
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
