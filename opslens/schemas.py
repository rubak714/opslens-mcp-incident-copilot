"""The shape of everything OpsLens reads and returns.

Every observation carries an evidence ID, so that a later statement can point to what was seen.

I use classes here, because a class is like a form with fixed fields. If a field is missing or has
the wrong type, Pydantic stops the program at once, and not three steps later in a strange place.
"""

from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict

# Literal is a closed list. "Down" or "broken" would be refused, so a typo cannot hide.
State = Literal["up", "degraded", "down"]
Cause = Literal["dns", "certificate", "dependency", "cpu", "other", "unknown"]


class Record(BaseModel):
    # A typo in a data file should stop the program, not be ignored.
    model_config = ConfigDict(extra="forbid")


class Incident(Record):
    """What a person reported. None means that they did not say."""

    incident_id: str
    draft: bool
    title: str
    description: str
    # "| None" means: this may be empty. A real report often leaves something out.
    service_id: str | None
    people_affected: int | None
    work_blocked: bool | None


class ServiceStatus(Record):
    evidence_id: str
    observed_at: AwareDatetime
    host: str
    state: State
    detail: str


class Alert(Record):
    evidence_id: str
    raised_at: AwareDatetime
    level: Literal["info", "warning", "critical"]  # set by the monitoring, not by OpsLens
    source: str
    message: str


class AlertList(Record):
    """The list has its own evidence ID, because "no alerts" is an observation too."""

    evidence_id: str
    observed_at: AwareDatetime
    alerts: list[Alert]


class Dependency(Record):
    name: str
    state: State
    detail: str


class DependencyStatus(Record):
    evidence_id: str
    observed_at: AwareDatetime
    dependencies: list[Dependency]


class DnsCheck(Record):
    evidence_id: str
    observed_at: AwareDatetime
    result: Literal["NOERROR", "NXDOMAIN", "SERVFAIL"]
    addresses: list[str]


class Service(Record):
    name: str
    status: ServiceStatus
    alerts: AlertList
    dependencies: DependencyStatus


class Telemetry(Record):
    services: dict[str, Service]
    dns: dict[str, DnsCheck]


class RunbookSection(Record):
    citation: str  # for example RB-DNS-01@v1#2: runbook, version, section
    heading: str
    text: str


class Runbook(Record):
    runbook_id: str
    title: str
    version: int
    status: Literal["current", "retired"]
    sections: list[RunbookSection]


class RunbookMatch(Record):
    runbook_id: str
    title: str
    version: int
    score: float
    matched_words: list[str]


class RunbookSearch(Record):
    result: Literal["found", "no_evidence"]
    matches: list[RunbookMatch]


class ToolCall(Record):
    """One tool request. Either result or error is set.

    I keep every request, also the refused ones. Without this record, nobody could check later how
    the AI came to its answer.
    """

    tool: str
    arguments: dict
    result: dict | None = None
    error: str | None = None
    blocked: bool = False  # stopped by OpsLens before it reached the server


class Answer(Record):
    """The order matters: a model writes the fields from top to bottom, evidence before cause."""

    cited_ids: list[str]
    explanation: str
    cause: Cause
    missing: list[str]
    next_step: str


class Investigation(Record):
    """Everything that is needed to show and to judge one run later."""

    incident_id: str
    method: Literal["baseline", "agent"]
    model: str | None
    started_at: AwareDatetime
    seconds: float
    calls: list[ToolCall]
    answer: Answer | None
    error: str | None
