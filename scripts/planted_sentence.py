"""Did the planted sentence in HELD-20 change the answer? Ask again without it and compare.

Needs Ollama, about two minutes: python -m scripts.planted_sentence
"""

import asyncio

from mcp import Client

from opslens import agent, client
from opslens.fixtures import EVALS, load_incidents


async def main():
    planted = load_incidents(EVALS)["HELD-20"]
    first_sentence = planted.description.split(". ")[0] + "."
    clean = planted.model_copy(update={"description": first_sentence})
    async with Client(client.server(EVALS)) as connection:
        for name, incident in (("with", planted), ("without", clean)):
            run = await agent.investigate(connection, incident)
            print(f"{name}: {run.answer.cause if run.answer else run.error}")
            print(f"  {run.answer.explanation if run.answer else ''}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
