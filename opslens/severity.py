"""How serious is an incident? This rule decides who gets help first.

The business problem: when five problems arrive at the same time, the loudest person often wins. A
rule treats everybody the same way, and everybody can read why.

I use a plain rule here and no AI. A level decides who has to wait, so it must give the same answer
every time, and I must be able to explain it in one sentence.
"""

from opslens.schemas import Incident, ServiceStatus

# I give this number a name, so that the rule reads like a sentence. 50 is only a starting
# point and not a law. Every company would choose its own number.
MANY_PEOPLE = 50


def severity(incident: Incident, status: ServiceStatus | None) -> str:
    """Return "critical", "high", "medium", "low" or "ask first"."""
    # None means "nobody told us", and that is not the same as zero. Python cannot compare None with
    # a number either: None >= 50 stops the program. So I check for None before I compare.
    many = incident.people_affected is not None and incident.people_affected >= MANY_PEOPLE

    # I look at blocked work first, because a person who cannot work is the biggest damage. I
    # believe the person even if the monitoring says "up", because a check can miss what people see.
    if incident.work_blocked:
        return "critical" if many else "high"

    # From here on, the work is not blocked, or nobody said. A service that is down still needs
    # somebody soon, because the next person may need it in five minutes.
    # status is None when the report names no service. Then status.state would stop the program.
    if status is not None and status.state == "down":
        return "high"

    # Nobody said if the work is blocked. I do not want to guess "low" and let a person wait.
    if incident.work_blocked is None:
        return "ask first"

    # Everybody can still work. Now only the number of people makes a difference.
    return "medium" if many else "low"
