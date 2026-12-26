"""Runs the baseline or the agent on the held-out incidents and records everything.

python -m scripts.evaluate baseline
python -m scripts.evaluate agent            (needs Ollama, about 1 to 2 minutes for each incident)
python -m scripts.evaluate agent --draft    (the six incidents in data/, for development)

The agent run goes on where it was interrupted. Delete the result file to start again.
"""

import argparse
import asyncio
import time
from datetime import UTC, datetime

from mcp import Client

from opslens import agent, baseline, client, model
from opslens.evaluation import RESULTS, load_runs, save_runs
from opslens.fixtures import DATA, EVALS, load_incidents
from opslens.schemas import Incident, Investigation


async def run_baseline(connection: Client, incident: Incident) -> Investigation:
    started_at, start = datetime.now(UTC), time.perf_counter()
    calls = await client.collect(connection, incident)
    return Investigation(
        incident_id=incident.incident_id,
        method="baseline",
        model=None,
        started_at=started_at,
        seconds=round(time.perf_counter() - start, 3),
        calls=calls,
        answer=baseline.judge(calls),
        error=None,
    )


async def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("method", choices=["baseline", "agent"])
    parser.add_argument("--draft", action="store_true")
    options = parser.parse_args()

    if options.method == "agent" and not model.is_ready():
        parser.error(f"{model.MODEL} is not available at {model.OLLAMA_URL}")

    folder = DATA if options.draft else EVALS
    file = RESULTS / f"{options.method}{'-draft' if options.draft else ''}.json"
    runs = load_runs(file) if options.method == "agent" else {}
    investigate = agent.investigate if options.method == "agent" else run_baseline
    async with Client(client.server(folder)) as connection:
        for incident in load_incidents(folder).values():
            if incident.incident_id in runs:
                continue
            run = await investigate(connection, incident)
            runs[incident.incident_id] = run
            save_runs(file, runs)
            # The result is not judged here, to keep the temptation small.
            print(f"{incident.incident_id}  {len(run.calls)} calls  {run.seconds} s", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
