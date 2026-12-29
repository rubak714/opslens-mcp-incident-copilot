"""The simple way: ask everything in a fixed order, then apply four fixed rules. No model.

The agent has to be better than this, otherwise nobody needs it.
"""

from opslens.schemas import Answer, ToolCall


def judge(calls: list[ToolCall]) -> Answer:
    """Go through the rules from top to bottom. The first one that fits decides."""
    # Tool name on the left, its result on the right. Then I can ask for a result by name.
    seen = {call.tool: call.result for call in calls if call.result}
    status = seen.get("get_service_status")
    if status is None:
        return answer("unknown", [], "No service could be looked at.")

    # DNS comes first. If the address cannot be found, everything behind it looks broken as well.
    dns = seen.get("get_dns_check")
    if dns and dns["result"] != "NOERROR":
        return answer("dns", [dns["evidence_id"]], f"The DNS check says {dns['result']}.")

    texts = {status["evidence_id"]: status["detail"]}
    alerts = seen.get("get_recent_alerts", {"alerts": []})["alerts"]
    texts |= {alert["evidence_id"]: alert["message"] for alert in alerts}
    certificate = [i for i, text in texts.items() if "certificate" in text.lower()]
    if certificate:
        return answer("certificate", certificate, "The observations mention the certificate.")

    dependencies = seen.get("get_dependency_status", {"dependencies": []})
    broken = [d["name"] for d in dependencies["dependencies"] if d["state"] != "up"]
    if broken:
        cited = [dependencies["evidence_id"]]
        return answer("dependency", cited, f"Not healthy: {', '.join(broken)}.")

    # Here is the weak spot of fixed rules: "no idle processor time" means the same, but this line
    # does not know it. This is the kind of case where the AI is better.
    cpu = [i for i, text in texts.items() if "cpu usage" in text.lower()]
    if cpu:
        return answer("cpu", cpu, "The observations mention the CPU usage.")
    return answer("unknown", [], "No rule fits the observations.")


def answer(cause: str, cited_ids: list[str], explanation: str) -> Answer:
    return Answer(
        cited_ids=cited_ids,
        explanation=explanation,
        cause=cause,
        missing=[],
        next_step="Hand the observations to a person.",
    )
