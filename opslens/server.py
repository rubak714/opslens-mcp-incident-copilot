"""The MCP server: six read-only tools over the fictional data in data/.

It reports what was observed, never what is wrong. The conclusion is the job of whoever asks.
I use MCP, because it is a common plug: any AI program that speaks MCP can use these tools.
Start it alone with: python -m opslens.server
"""

import sys
from pathlib import Path
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from opslens.fixtures import DATA, load_telemetry
from opslens.runbooks import load_runbooks, search
from opslens.schemas import (
    AlertList,
    DependencyStatus,
    DnsCheck,
    Runbook,
    RunbookSearch,
    Service,
    ServiceStatus,
)

# The folder comes from whoever starts the server. No tool can change it.
TELEMETRY = load_telemetry(Path(sys.argv[1]) if __name__ == "__main__" and sys.argv[1:] else DATA)
RUNBOOKS = load_runbooks()

mcp = MCPServer(
    "OpsLens",
    instructions="Read-only tools over fictional incident data. Cite evidence IDs and citations.",
    log_level="WARNING",
)
# I write the read-only promise once and put it on every tool below with "@read_only". The real
# protection is that no function in this file writes anything.
read_only = mcp.tool(
    annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False)
)


def find_service(service_id: str) -> Service:
    """Three tools need this step, so it stands here once and not three times."""
    # The answer lists what is allowed and does not repeat the input, which could be anything.
    if service_id not in TELEMETRY.services:
        raise ToolError(f"Unknown service_id. Known: {', '.join(TELEMETRY.services)}")
    return TELEMETRY.services[service_id]


@read_only
def get_service_status(service_id: str) -> ServiceStatus:
    """Get the last observed state of one service."""
    return find_service(service_id).status


@read_only
def get_recent_alerts(service_id: str) -> AlertList:
    """Get the recent monitoring alerts of one service. An empty list means no alerts."""
    return find_service(service_id).alerts


@read_only
def get_dependency_status(service_id: str) -> DependencyStatus:
    """Get the last observed state of everything that one service depends on."""
    return find_service(service_id).dependencies


@read_only
def get_dns_check(
    host: Annotated[str, Field(description="Copy it from the answer of get_service_status")],
) -> DnsCheck:
    """Get the stored DNS result of one known host. No real DNS query is made."""
    if host not in TELEMETRY.dns:
        raise ToolError(f"Unknown host. Known: {', '.join(TELEMETRY.dns)}")
    return TELEMETRY.dns[host]


@read_only
def search_runbooks(query: Annotated[str, Field(max_length=500)]) -> RunbookSearch:
    """Find runbooks by describing the symptom. Says no_evidence when none fits."""
    return search(query, RUNBOOKS)


@read_only
def get_runbook(
    runbook_id: str, version: Annotated[int | None, Field(description="Default: current")] = None
) -> Runbook:
    """Get one runbook. Every section has a citation with the runbook ID and version."""
    for runbook in RUNBOOKS:
        wanted = runbook.status == "current" if version is None else runbook.version == version
        if runbook.runbook_id == runbook_id and wanted:
            return runbook
    known = ", ".join(f"{r.runbook_id} v{r.version} ({r.status})" for r in RUNBOOKS)
    raise ToolError(f"Unknown runbook_id or version. Known: {known}")


if __name__ == "__main__":
    mcp.run()
