"""Reads the fictional incidents and telemetry."""

import json
from pathlib import Path

from pydantic import TypeAdapter

from opslens.schemas import Incident, Telemetry

DATA = Path(__file__).parent.parent / "data"


def load_incidents() -> dict[str, Incident]:
    text = (DATA / "incidents.json").read_text(encoding="utf-8")
    incidents = TypeAdapter(list[Incident]).validate_python(json.loads(text))
    return {incident.incident_id: incident for incident in incidents}


def load_telemetry() -> Telemetry:
    return Telemetry.model_validate_json((DATA / "telemetry.json").read_text(encoding="utf-8"))
