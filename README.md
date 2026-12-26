# OpsLens MCP Incident Copilot

**"The payroll portal is down." What do we really know?** OpsLens collects evidence for an IT incident
through six read-only MCP tools. Every line it shows has an ID, and when no runbook fits, it says so.

[![CI](https://github.com/rubak714/opslens-mcp-incident-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/opslens-mcp-incident-copilot/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![MCP over stdio](https://img.shields.io/badge/MCP-stdio-6D28D9)
![Pydantic](https://img.shields.io/badge/pydantic-typed%20data-BE185D?logo=pydantic&logoColor=white)
![Tools are read-only](https://img.shields.io/badge/tools-read--only-047857)
![Fictional data](https://img.shields.io/badge/data-fictional-C2410C)
[![License: MIT](https://img.shields.io/badge/license-MIT-0F766E)](LICENSE)

![Block diagram: a report goes to the client, the client asks the MCP server six questions, and the result is an evidence report. Severity is open and a model is not built yet](docs/diagrams/how-it-works.svg)

> [!IMPORTANT]
> **Status: first milestone, in progress.** The MCP server, the client and the runbook search work.
> There is **no AI model yet**, so OpsLens collects evidence and does not name a cause. All services,
> incidents and runbooks are fictional. Claude, an AI assistant, wrote most of it, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

| 🔎 Understand | 🛠️ Use | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Start it](#-start-it) | [Results](#-results) |
| [The tools](#-the-tools) | [Look inside with the Inspector](#-look-inside-with-the-inspector) | [Tests](#-tests) |
| [Decisions](#-decisions-and-their-price) | [Change an incident](#-change-an-incident) | [Limits and next steps](#-limits-and-next-steps) |

## 🧭 The problem

Somebody reports that a portal is down. The first minutes go into the same questions every time: is the
service up, what do the alerts say, is something behind it broken, is there a runbook? A quick guess is
dangerous, because different faults look the same from the outside.

**Goals:** ask these questions in the same way each time, show where each answer comes from, and say
openly what is unknown.

**Not a goal:** repairing anything, monitoring real systems, or replacing the person who decides.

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

## 🚀 Start it

You need Python 3.13. No account, no key and no internet connection after the installation.

```bash
git clone https://github.com/rubak714/opslens-mcp-incident-copilot
cd opslens-mcp-incident-copilot
python -m venv .venv
source .venv/bin/activate               # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m opslens.client incident INC-006
```

INC-006 is the case where two observations contradict each other, and no runbook fits:

```
INC-006 (draft): Is the file share down or not?
The monitoring page shows the file share in red, but I can still open my files. Is it down or not?

1. get_service_status(service_id=file-share)
     [EV-FILES-STATUS] up: Test file opened in 40 ms.
2. get_recent_alerts(service_id=file-share)
     [EV-FILES-ALERT-1] critical: files.corp.example: host does not answer
3. get_dependency_status(service_id=file-share)
     [EV-FILES-DEPS] storage up: All volumes online.
     [EV-FILES-DEPS] directory up: Answers in 3 ms.
4. get_dns_check(host=files.corp.example)
     [EV-FILES-DNS] NOERROR 192.0.2.15
5. search_runbooks(query=Is the file share down or not? The monitoring [...])
     NO EVIDENCE: no runbook fits this description

Not in the report: people_affected
Severity: not decided, the rule is still open
Cause: not decided, this version only collects evidence
```

| Command | What it does |
|---|---|
| `python -m opslens.client tools` | asks the server what it offers |
| `python -m opslens.client call get_dns_check host=payroll.corp.example` | calls one tool |
| `python -m opslens.client incident INC-001` | collects the evidence for one incident, `INC-001` to `INC-006` |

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
file, and change `NXDOMAIN` to `NOERROR`. Run `INC-001` again: line 4 changes, the others stay, and now
the observations contradict each other. The files are explained in [data/README.md](data/README.md).

## 📊 Results

`python -m scripts.check_search` asks the runbook search 16 questions:

| Question | Result |
|---|---|
| Right runbook comes first | 10 of 12 |
| Says "no evidence" when no runbook exists | 4 of 4 |

It misses "The machine is crawling and the fans are loud", because the search compares words and not
meaning. The questions are few, and Claude wrote them together with the runbooks, so this is a starting
point and no proof of quality: [evaluation](docs/05-evaluation.md)

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest
```

They cover malformed data, refused input, retired runbooks, missing evidence, a server that hangs, and
one complete run with the server in a second process. One test is skipped on purpose: it holds the place
for [my own tests](docs/03-my-contribution.md).

## 🧠 Decisions and their price

| Decision | Why | The price |
|---|---|---|
| Tools can only read | a wrong conclusion cannot break anything | a person has to do every repair |
| Known services and hosts only | a tool cannot be used to reach other systems | each new service must be added to the data |
| Search and runbook are separate tools | a hit in the search is not yet something to cite | one more call |
| Simple word search first | easy to explain, and a baseline for a smarter one | it does not understand other words for the same thing |
| Severity is a rule, not a model answer | the same incident always gets the same level | somebody has to write a good rule |

The alternatives: [decisions](docs/02-decisions.md)

## 🐞 What went wrong on the way

The file share incident first got the runbook for high CPU usage, because both texts spoke about what the
"monitoring page shows". The runbook now describes the symptom and not the place where it is displayed.
Details: [debug log](docs/04-debug-log.md)

## 🚧 Limits and next steps

- The data is a frozen picture. Nothing is measured live.
- The client always asks in the same order. It does not choose.
- The severity rule and the citation check are [still open](docs/03-my-contribution.md).

Next milestone, not built yet: a language model chooses the tools itself, with a fixed limit of calls,
and every statement must cite an ID that was really seen.

## 🙋 Who made this

I am Rubaiya. I chose the project and set its frame: fictional data, read-only tools, a severity rule and an
evidence check that I write myself. Claude, an AI assistant, designed and wrote the code, the tests, the draft
incidents, the runbooks and the first version of the documents. My own parts and runs are recorded in
[my contribution](docs/03-my-contribution.md), and everything else in [AI assistance](docs/AI_ASSISTANCE.md).

<details>
<summary>📁 Folders in this repository</summary>

```
opslens/      server, client, runbook search, data shapes, and the two open parts
data/         incidents, telemetry, runbooks, search questions
scripts/      the check of the runbook search
tests/        automatic tests
docs/         problem, decisions, my contribution, debug log, evaluation, AI assistance
```

</details>

<details>
<summary>📖 Sources</summary>

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (MIT), used as a library
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector), used for testing
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT), copied into CLAUDE.md
- Reserved example names ([RFC 2606](https://www.rfc-editor.org/rfc/rfc2606)) and addresses ([RFC 5737](https://www.rfc-editor.org/rfc/rfc5737))

</details>

[MIT License](LICENSE)
