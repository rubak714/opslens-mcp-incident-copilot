"""How serious is an incident? This rule is reserved for Rubaiya and is still open.

What to decide, and how to test it: docs/03-my-contribution.md
"""

from opslens.schemas import Incident, ServiceStatus


def severity(incident: Incident, status: ServiceStatus | None) -> str:
    """Return a severity level. status is None when the report names no service."""
    raise NotImplementedError("The severity rule is still open")
