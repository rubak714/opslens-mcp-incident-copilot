# OpsLens MCP Incident Copilot

**"The payroll portal is down." What do we really know?** OpsLens investigates an IT incident through
six read-only MCP tools. A small language model that runs locally chooses the tools and names a likely
cause, and every observation has an ID that can be checked.

[![CI](https://github.com/rubak714/opslens-mcp-incident-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/opslens-mcp-incident-copilot/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![MCP over stdio](https://img.shields.io/badge/MCP-stdio-6D28D9)
![Pydantic](https://img.shields.io/badge/pydantic-typed%20data-BE185D?logo=pydantic&logoColor=white)
![Tools are read-only](https://img.shields.io/badge/tools-read--only-047857)
![Local model with Ollama](https://img.shields.io/badge/model-Qwen3%204B%20with%20Ollama-1D4ED8?logo=ollama&logoColor=white)
![Docker](https://img.shields.io/badge/docker-compose-2496ED?logo=docker&logoColor=white)
![Fictional data](https://img.shields.io/badge/data-fictional-C2410C)
[![License: MIT](https://img.shields.io/badge/license-MIT-0F766E)](LICENSE)

![Screen of OpsLens: on the left the tools that the model used and what they returned, on the right its answer with cited evidence and two open checks](docs/screenshots/app.png)

> [!IMPORTANT]
> **Status: in progress.** The agent works and is measured. Its answers have **not passed a citation check
> or a severity rule yet**, because those two parts are mine and still open. All services, incidents and
> runbooks are fictional. Claude, an AI assistant, wrote most of it, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

| 🔎 Understand | 🛠️ Use | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Start it](#-start-it) | [Results](#-results) |
| [How it works](#-how-it-works) | [Look inside with the Inspector](#-look-inside-with-the-inspector) | [Tests](#-tests) |
| [The agent](#-the-agent) | [Change an incident](#-change-an-incident) | [What went wrong](#-what-went-wrong-on-the-way) |
| [Decisions](#-decisions-and-their-price) | | [Limits and next steps](#-limits-and-next-steps) |

## 🧭 The problem

Somebody reports that a portal is down. The first minutes go into the same questions every time: is the
service up, what do the alerts say, is something behind it broken, is there a runbook? A quick guess is
dangerous, because different faults look the same from the outside.

**Goals:** ask these questions with tools that can only look, show where each answer comes from, and say
openly what is unknown.

**Not a goal:** repairing anything, monitoring real systems, or replacing the person who decides.

## 🧩 How it works

![Block diagram: a report goes to the agent, the agent asks the MCP server within fixed limits, and the answer has a cause and cited evidence. The citation check and the severity rule are open](docs/diagrams/how-it-works.svg)

## 🧰 The tools

| Tool | Question it answers |
|---|---|
| `get_service_status(service_id)` | What state was last observed? |
| `get_recent_alerts(service_id)` | What did the monitoring report? |
| `get_dependency_status(service_id)` | Is something behind the service broken? |
| `get_dns_check(host)` | Does the name resolve? It reads a stored result and makes no real query. |
| `search_runbooks(query)` | Which runbook fits these symptoms? The answer can be `no_evidence`. |
| `get_runbook(runbook_id, version)` | What does it say? Each section has a citation such as `RB-CERT-01@v2#3`. |

The server never says what is wrong. It reports what was seen, and leaves the conclusion to whoever asks.

## 🤖 The agent

A small language model that runs locally chooses the tools. What it asks for is a wish and not a permission:

| Limit | How it works |
|---|---|
| Allowed tools | OpsLens has its own list. A tool that is not on it is neither offered nor run. |
| Eight calls | After that the model has to answer with what it has seen. |
| No repetition | The same question is stopped the second time. |
| Fixed shape | The answer has a cause from a list, cited IDs, open points and a next step. Anything else is refused. |
| Injected text | Reports and alerts are marked as data. Two of the 20 test incidents try to give orders. |

**Two checks are still missing, and the screen says so with every answer:** nobody verifies yet that a cited
ID was really seen, and the severity rule is not written. [Both are my part](docs/03-my-contribution.md).

## 🚀 Start it

With Docker, the screen opens with recorded runs of the real model. No account and no key:

```bash
git clone https://github.com/rubak714/opslens-mcp-incident-copilot
cd opslens-mcp-incident-copilot
docker compose up -d --build --wait     # then open http://localhost:8000
```

For live runs, start the model too. The download is about 2.5 GB, and one incident takes one to two minutes
without a graphics card:

```bash
docker compose --profile model up -d
docker compose exec ollama ollama pull qwen3:4b-instruct  # not tested yet, see the evaluation page
```

<details>
<summary>Without Docker</summary>

You need Python 3.13, and [Ollama](https://ollama.com/) for live runs.

```bash
python -m venv .venv
source .venv/bin/activate               # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m opslens.web                   # then open http://localhost:8000
```

| Command | What it does |
|---|---|
| `python -m opslens.client tools` | asks the server what it offers |
| `python -m opslens.client call get_dns_check host=payroll.corp.example` | calls one tool |
| `python -m opslens.client incident INC-001` | collects evidence in a fixed order, without a model |

</details>

## 🔬 Look inside with the Inspector

The [MCP Inspector](https://github.com/modelcontextprotocol/inspector) is the official test tool for MCP
servers. It knows nothing about OpsLens, so it shows that the server follows the protocol. It needs Node.js.

```bash
npx @modelcontextprotocol/inspector python -m opslens.server
```

![The MCP Inspector lists six tools and shows the result of one call to get_dns_check](docs/screenshots/inspector.png)

<sub>Real call from 26 December 2026, made by Claude during development. My own run is
[still open](docs/03-my-contribution.md).</sub>

## 🔧 Change an incident

Open [data/telemetry.json](data/telemetry.json), find `payroll.corp.example` under `dns` at the end of the
file, and change `NXDOMAIN` to `NOERROR`. Then `python -m opslens.client incident INC-001` shows a
different line 4. The others stay, and now the observations contradict each other. The files are explained in [data/README.md](data/README.md).

## 📊 Results

Twenty new incidents, written and committed before the agent existed. The opponent is a program with four
fixed rules and no model.

<!-- summary:start -->
| Question | Agent | Fixed rules |
|---|---|---|
| Right cause | 17 of 20 | 13 of 20 |
| … when the cause is clear | 15 of 16 | 10 of 16 |
| … when 'unknown' is right | 2 of 4 | 3 of 4 |
| Cites the deciding evidence | 18 of 18 | 11 of 18 |
| Citation check | open, not written yet | open, not written yet |
| No usable answer | 0 | 0 |
| Tool requests stopped by OpsLens | 0 of 82 | 0 of 102 |
| Tool calls for one incident (median) | 4 | 5 |
| Time for one incident (median) | 76 s | 0.011 s |
<!-- summary:end -->

What I take from it:

- **The agent understands other words.** "No idle processor time" is a CPU problem for the model. The rules
  only know the words that somebody wrote into them.
- **The agent is too sure of itself.** It finds a cause where nobody can know one yet. The rules are better
  at saying "unknown".
- **17 against 13 is not a proof.** They disagree in eight cases, and with so few a difference like this also
  happens by chance.
- The rules need less than a second. The model needs more than a minute.

Each case, the mistakes and the limits: [evaluation](docs/05-evaluation.md)

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest
```

A scripted model stands in for the real one, so the tests need no Ollama. They cover a tool that restarts a
service and must never run, the call limit, answers without the right shape, a missing model, refused input,
retired runbooks, a server that hangs, and text from the model that must not run in the browser. One test is skipped on purpose: it holds the place
for [my own tests](docs/03-my-contribution.md).

## 🧠 Decisions and their price

| Decision | Why | The price |
|---|---|---|
| Tools can only read | a wrong conclusion cannot break anything | a person has to do every repair |
| Known services and hosts only | a tool cannot be used to reach other systems | each new service must be added to the data |
| Search and runbook are separate tools | a hit in the search is not yet something to cite | one more call |
| Small local model | no key, no costs, no data leaves the computer | slower and less able than a hosted one |
| Simple word search first | easy to explain, and a baseline for a smarter one | it does not understand other words for the same thing |
| Fixed rules as the opponent | shows if the model is worth its time | the comparison can turn out badly |
| Severity is a rule, not a model answer | the same incident always gets the same level | somebody has to write a good rule |

The alternatives: [decisions](docs/02-decisions.md)

## 🐞 What went wrong on the way

| Problem | How it was found | What changed |
|---|---|---|
| The model reported a DNS result that it had never seen. The word came from the runbook | reading the trace of the first run | the tool now says where the host name comes from |
| A file share got the runbook for high CPU usage | running all six drafts | the runbook describes the symptom, not the screen that shows it |
| The model sees a contradiction and explains it away | the sixth draft | not solved, two clearer instructions did not help |

Details: [debug log](docs/04-debug-log.md)

## 🚧 Limits and next steps

- The data is a frozen picture. Nothing is measured live.
- The severity rule and the citation check are [still open](docs/03-my-contribution.md).
- Even a correct ID does not prove that the sentence next to it is true.
- Only one model was tested, once, on 20 incidents that Claude wrote.
- The runbook search [misses other words for the same thing](docs/05-evaluation.md#-the-runbook-search).

Next, not built yet: a person accepts or rejects an answer in the app, and a search by meaning has to beat
the word search.

## 🙋 Who made this

I am Rubaiya. I chose the project and set its frame: fictional data, read-only tools, a severity rule and an
evidence check that I write myself. Claude, an AI assistant, designed and wrote the code, the tests, the draft
incidents, the runbooks and the first version of the documents. My own parts and runs are recorded in
[my contribution](docs/03-my-contribution.md), and everything else in [AI assistance](docs/AI_ASSISTANCE.md).

<details>
<summary>📁 Folders in this repository</summary>

```
opslens/      server, client, agent, fixed rules, runbook search, screen, and the two open parts
data/         six draft incidents, telemetry, runbooks, search questions
evals/        20 held-out incidents, the answer key, and the recorded runs
scripts/      run the evaluation, write the numbers into the documents
tests/        automatic tests
docs/         problem, decisions, my contribution, debug log, evaluation, AI assistance
```

</details>

<details>
<summary>📖 Sources</summary>

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (MIT), used as a library
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector), used for testing
- [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) (Apache 2.0) and [Ollama](https://github.com/ollama/ollama) (MIT), not included here
- [Flask](https://flask.palletsprojects.com/) (BSD) for the screen
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT), copied into CLAUDE.md
- Reserved example names ([RFC 2606](https://www.rfc-editor.org/rfc/rfc2606)) and addresses ([RFC 5737](https://www.rfc-editor.org/rfc/rfc5737))

</details>

[MIT License](LICENSE)
