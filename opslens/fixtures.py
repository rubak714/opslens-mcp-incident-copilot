"""Reads the fictional incidents and telemetry."""

import json
from pathlib import Path

from pydantic import TypeAdapter

from opslens.schemas import Incident, Telemetry

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
EVALS = ROOT / "evals"  # incidents that nobody used while building


def load_incidents(folder: Path = DATA) -> dict[str, Incident]:
    text = (folder / "incidents.json").read_text(encoding="utf-8")
    incidents = TypeAdapter(list[Incident]).validate_python(json.loads(text))
    return {incident.incident_id: incident for incident in incidents}


def load_telemetry(folder: Path = DATA) -> Telemetry:
    return Telemetry.model_validate_json((folder / "telemetry.json").read_text(encoding="utf-8"))
