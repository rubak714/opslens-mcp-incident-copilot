"""The screen. It shows recorded runs, and can start a live one when a model is available.

Start it with: python -m opslens.web
"""

import asyncio
import threading

from flask import Flask, abort, redirect, render_template, request, url_for
from mcp import Client

from opslens import agent, client, model, reviews
from opslens.checks import citation_state, severity_level
from opslens.evaluation import (
    RESULTS,
    cites_deciding_evidence,
    load_answers,
    load_runs,
    right_cause,
    summarise,
)
from opslens.fixtures import DATA, EVALS, load_incidents
from opslens.schemas import Incident, Investigation
from opslens.trace import grade

app = Flask(__name__)
app.jinja_env.filters["lines"] = client.describe
# scripts/build_demo.py sets this to True. The public pages are only files, so buttons cannot work.
app.jinja_env.globals["demo"] = False

DRAFTS = load_incidents(DATA)
HELD_OUT = load_incidents(EVALS)
ANSWERS = load_answers()
RUNS = {
    method: load_runs(RESULTS / f"{method}.json") | load_runs(RESULTS / f"{method}-draft.json")
    for method in ("agent", "baseline")
}
# Two live runs at once would share one processor, and both would crawl.
one_at_a_time = threading.Lock()


@app.before_request
def only_own_forms():
    # Without this, any website open in the same browser could send a form to this app.
    origin = request.headers.get("Origin")
    if request.method == "POST" and origin and origin != request.host_url.rstrip("/"):
        abort(403)


def find_incident(incident_id: str) -> Incident:
    return (DRAFTS | HELD_OUT).get(incident_id) or abort(404)


def show(incident: Incident, run: Investigation | None, live: bool, problem: str = ""):
    calls = run.calls if run else []
    expected = ANSWERS.get(incident.incident_id)
    return render_template(
        "incident.html",
        drafts=DRAFTS,
        held_out=HELD_OUT,
        incident=incident,
        run=run,
        live=live,
        problem=problem,
        baseline=RUNS["baseline"].get(incident.incident_id),
        expected=expected,
        right=run and expected and right_cause(run, expected),
        citations=citation_state(run) if run else "open",
        severity=severity_level(incident, calls),
        steps=grade(run) if run else {},
        reviews=reviews.load(incident.incident_id),
        model_ready=model.is_ready(),
        model_name=model.MODEL,
    )


@app.get("/")
def start():
    return incident_page("INC-001")


@app.get("/incident/<incident_id>")
def incident_page(incident_id: str):
    return show(find_incident(incident_id), RUNS["agent"].get(incident_id), live=False)


# The page is for people. This address gives the same facts to another program, for example a ticket
# system. It only reads saved runs, so nobody can start the slow model from outside.
@app.get("/api/incidents/<incident_id>")
def incident_data(incident_id: str):
    incident = find_incident(incident_id)
    run = RUNS["agent"].get(incident_id)
    return {
        "incident": incident.model_dump(mode="json"),
        "recorded_run": run.model_dump(mode="json") if run else None,
        "citations": citation_state(run) if run else None,
        "severity": severity_level(incident, run.calls if run else []),
        "steps": grade(run) if run else None,
    }


@app.post("/incident/<incident_id>")
def live_run(incident_id: str):
    incident = find_incident(incident_id)
    if not one_at_a_time.acquire(blocking=False):
        return show(incident, None, live=True, problem="Another live run is still going on."), 409
    try:
        run = asyncio.run(investigate(incident))
    finally:
        one_at_a_time.release()
    return show(incident, run, live=True)


@app.post("/incident/<incident_id>/review")
def review(incident_id: str):
    find_incident(incident_id)
    verdict, note = request.form.get("verdict"), request.form.get("note", "").strip()
    if verdict not in ("agree", "disagree") or len(note) > 500:
        abort(400)
    reviews.save(incident_id, verdict == "agree", note)
    return redirect(url_for("incident_page", incident_id=incident_id))


async def investigate(incident: Incident) -> Investigation:
    folder = DATA if incident.incident_id in DRAFTS else EVALS
    async with Client(client.server(folder)) as connection:
        return await agent.investigate(connection, incident)


@app.get("/results")
def results():
    held_out = {
        method: {i: run for i, run in runs.items() if i in ANSWERS} for method, runs in RUNS.items()
    }
    if any(HELD_OUT.keys() - runs.keys() for runs in held_out.values()):
        return "The recorded results are not complete. Run scripts.evaluate first.", 503
    rows = [
        {
            "incident": incident,
            "expected": ANSWERS[incident_id],
            **{
                method: {
                    "run": runs[incident_id],
                    "right": right_cause(runs[incident_id], ANSWERS[incident_id]),
                    "evidence": cites_deciding_evidence(runs[incident_id], ANSWERS[incident_id]),
                }
                for method, runs in held_out.items()
            },
        }
        for incident_id, incident in HELD_OUT.items()
    ]
    return render_template(
        "results.html",
        rows=rows,
        summary={method: summarise(runs, ANSWERS) for method, runs in held_out.items()},
        model_name=next(iter(held_out["agent"].values())).model,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(port=8000)
