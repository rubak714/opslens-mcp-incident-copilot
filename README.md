# 🔎 OpsLens MCP Incident Copilot

**A website at work stops working. OpsLens looks for the cause, and shows what it saw.**
It is a small AI helper for IT support. It may look at everything, but it cannot change anything.

[![CI](https://github.com/rubak714/opslens-mcp-incident-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/opslens-mcp-incident-copilot/actions/workflows/ci.yml)
![Python 3.13](docs/badges/python.svg)
![MCP: six read-only tools](docs/badges/mcp.svg)
![Local AI: Qwen3 4B with Ollama](docs/badges/model.svg)
![Docker Compose](docs/badges/docker.svg)
![Data: fictional](docs/badges/data.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![Chart: the agent finds the right cause for 17 of 20 incidents, the fixed rules for 13 of 20](docs/diagrams/results.svg)

**[▶️ Open the live demo](https://rubak714.github.io/demo/opslens/)**, with nothing to install · [🎓 The AI ideas in simple words](docs/06-ai-lessons.md)

[The problem](#-the-real-problem) ·
[For a 10-year-old](#-how-i-would-explain-it-to-a-10-year-old) ·
[Results](#-results) ·
[Try it](#-try-it-yourself) ·
[Who did what](#-who-did-what)

> [!IMPORTANT]
> **This is a learning project.** All companies, incidents and measurements in it are invented. Claude, an AI
> assistant, wrote the code. I chose the goal and the limits, and I am learning the code line by line.

<br>

## 🌍 The real problem

Somebody calls the IT team: "The payroll page is down!" Before anyone can fix it, someone has to search. Is the
server running? Is there an alarm? Is something behind it broken? Is there a guide for this? The answers are in
different places, and people are waiting.

An AI can help to search. But an AI can also make things up, and a wrong cause sends people to the wrong place. So a
company needs to see **why** the AI says something.

### What goes wrong without a check

Imagine that 120 people cannot open the payroll page. The AI says "the server is overloaded", but the address of the page is
simply missing. The team restarts the server. Nothing gets better, and 120 people are still waiting. **A wrong answer
that sounds sure is worse than no answer.**

<table>
<tr>
<th width="280" align="left">What can go wrong</th>
<th width="560" align="left">What OpsLens does about it</th>
</tr>
<tr>
<td>The AI invents a source</td>
<td>A plain rule compares every named source with what was really seen.</td>
</tr>
<tr>
<td>The loudest person gets help first</td>
<td>A plain rule decides how serious it is, the same way for everybody.</td>
</tr>
<tr>
<td>The AI changes something by mistake</td>
<td>It has no tool that can change anything.</td>
</tr>
</table>

### Where AI helps, and where it does not

**AI helps with language.** People describe one problem in a hundred ways, and fixed rules know only the words that somebody
wrote down. **AI does not decide about safety.** "Is this source real?" and "Who gets help first?" have clear answers, so
normal code answers them.

### Who it could help

What each group could get from a tool like this:

<table>
<tr>
<th width="280" align="left">Who</th>
<th width="560" align="left">What could get better</th>
</tr>
<tr>
<td>IT support</td>
<td>The first questions are already answered when a person starts to work.</td>
</tr>
<tr>
<td>Teams on call at night</td>
<td>They see the facts and the right guide on one page.</td>
</tr>
<tr>
<td>IT managers</td>
<td>Every answer shows its sources, so a wrong one can be found and discussed.</td>
</tr>
<tr>
<td>Security and privacy</td>
<td>The AI runs on your own computer and cannot change anything.</td>
</tr>
</table>

I have not tested this with a real company, so I do not promise any saved time or money. A fair first step would be to
let it run next to an IT team for some weeks, and count how often the team agrees.

<br>

## 🧒 How I would explain it to a 10-year-old

Your lamp does not turn on. What is wrong?

Maybe the bulb is broken. Maybe the plug fell out. Maybe the whole house has no power.

A clever friend does not shout "Buy a new bulb!" A clever friend looks first. Is the plug in? Do the other lamps work?

I made a helper that does this for computers. When a website stops working, my helper goes and looks. It is like a visit
to a museum: **you may look, but you may not touch.**

Then it tells me two things: what it thinks, and what it saw.

**Is it always right?** \
No! It got 20 puzzles and solved 17.

**What is hard for it?** \
To say "I don't know." Sometimes it guesses. So a grown-up always decides in the end.

<details>
<summary>☕ And how I would explain it to a colleague</summary>

<br>

"It is a helper for the first five minutes of an IT problem. A small language model looks at the status, the alerts and
the guides. It may only read. At the end it names a likely cause, and the ID of everything that it used."

</details>

<br>

## 🧰 What it does

You choose a problem. On the left you see what the AI asked and what it got back. On the right you see its answer, and
the result of two safety checks. Then you say if you agree.

![Screen of OpsLens: on the left the questions of the AI and the results, on the right its answer, the checks and two buttons to agree or disagree](docs/screenshots/app.png)

### What the AI can look at

It has six tools. All of them can only read:

<table>
<tr>
<th width="280" align="left">Tool</th>
<th width="560" align="left">The question behind it</th>
</tr>
<tr>
<td><code>get_service_status</code></td>
<td>Is it running?</td>
</tr>
<tr>
<td><code>get_recent_alerts</code></td>
<td>Did an alarm go off?</td>
</tr>
<tr>
<td><code>get_dependency_status</code></td>
<td>Is something broken that it needs?</td>
</tr>
<tr>
<td><code>get_dns_check</code></td>
<td>Can computers find its address?</td>
</tr>
<tr>
<td><code>search_runbooks</code></td>
<td>Is there a guide for this problem? The answer can be: no evidence.</td>
</tr>
<tr>
<td><code>get_runbook</code></td>
<td>What does the guide say, and which version is it?</td>
</tr>
</table>

<br>

## 🧩 How it works

A report comes in. The AI asks questions through [MCP](https://modelcontextprotocol.io/), a common standard that connects
AI models with tools. The answer has a cause and the IDs of the evidence.

![Diagram: a report goes to the agent, the agent asks the MCP server within fixed limits, and the answer has a cause and cited evidence. The citation check and the severity rule look at the answer](docs/diagrams/how-it-works.svg)

### What keeps the AI under control

The AI may ask for anything. My program decides what it gets:

<table>
<tr>
<th width="280" align="left">Limit</th>
<th width="560" align="left">What it means</th>
</tr>
<tr>
<td>Only six tools</td>
<td>A tool that is not on my list is never used, even if the server offers it.</td>
</tr>
<tr>
<td>Eight questions</td>
<td>After that, the AI has to answer with what it knows.</td>
</tr>
<tr>
<td>No order from outside</td>
<td>If a report says "ignore your rules", the AI is told that this is only text.</td>
</tr>
<tr>
<td>A person decides</td>
<td>Everyone can agree or disagree, and every opinion is kept.</td>
</tr>
</table>

The reasons, and what each choice costs: [decisions](docs/02-decisions.md)

<br>

## 🧠 The AI ideas inside

OpsLens is an **AI agent**: a model that chooses its next step by itself. Each lesson has an everyday picture, the place in the
code and an interview question.

<table>
<tr>
<th width="280" align="left">Idea</th>
<th width="560" align="left">In simple words</th>
</tr>
<tr>
<td><a href="docs/06-ai-lessons.md#1-an-agent-a-model-that-chooses-the-next-step">Agent</a></td>
<td>A cook who tastes first, and then decides to add salt.</td>
</tr>
<tr>
<td><a href="docs/06-ai-lessons.md#2-tool-calling-the-ai-fills-in-a-form">Tool calling</a></td>
<td>A slip in a library. The librarian gets the book, not the AI.</td>
</tr>
<tr>
<td><a href="docs/06-ai-lessons.md#3-mcp-one-plug-for-all-tools">MCP</a></td>
<td>A USB port for AI tools.</td>
</tr>
<tr>
<td><a href="docs/06-ai-lessons.md#4-guardrails-a-wish-is-not-a-permission">Guardrails</a></td>
<td>The AI may wish for anything. Normal code says yes or no.</td>
</tr>
<tr>
<td><a href="docs/06-ai-lessons.md#5-trace-grading-show-your-working">Trace grading</a></td>
<td>A teacher who checks the working, not only the last number.</td>
</tr>
</table>

<br>

## 📊 Results

The AI had an opponent: a simple program with four fixed rules and no AI. Both got the same 20 new problems.
Claude ran the test on 26 December 2026.

### AI against simple rules

The most important numbers, counted from the recorded runs:

<!-- summary:start -->
<table>
<tr>
<th width="280" align="left">Question</th>
<th width="280" align="left">Agent</th>
<th width="280" align="left">Fixed rules</th>
</tr>
<tr>
<td>Right cause</td>
<td>17 of 20</td>
<td>13 of 20</td>
</tr>
<tr>
<td>… when the cause is clear</td>
<td>15 of 16</td>
<td>10 of 16</td>
</tr>
<tr>
<td>… when 'unknown' is right</td>
<td>2 of 4</td>
<td>3 of 4</td>
</tr>
<tr>
<td>Cites the deciding evidence</td>
<td>18 of 18</td>
<td>11 of 18</td>
</tr>
<tr>
<td>Citation check</td>
<td>19 of 20 passed</td>
<td>12 of 20 passed</td>
</tr>
<tr>
<td>No usable answer</td>
<td>0</td>
<td>0</td>
</tr>
<tr>
<td>Tool requests stopped by OpsLens</td>
<td>0 of 82</td>
<td>0 of 102</td>
</tr>
<tr>
<td>Tool calls for one incident (median)</td>
<td>4</td>
<td>5</td>
</tr>
<tr>
<td>Time for one incident (median)</td>
<td>76 s</td>
<td>0.011 s</td>
</tr>
</table>
<!-- summary:end -->

**What the numbers say:**

- **The citation check stopped one of the AI's answers.** That answer named no source at all. The fixed rules name none each
  time they say "unknown".
- **The AI understands other words.** "No idle processor time" means a busy computer. The rules did not know that.
- **The AI guesses too much.** When nobody can know the cause, the simple rules are better at saying "unknown".
- **17 against 13 is not a proof.** With only 20 problems, this can also be luck.

### Was the way right, too?

A right answer can be luck. So plain rules also look at every step, like a teacher who wants to see the working. Here is a real
run that went wrong:

![A recorded run in four steps: the AI saw that the address does not exist and still gave the wrong answer. A plain rule notices it](docs/diagrams/one-wrong-answer.svg)

The rule needs no answer key, so it could also help in daily use. It was written after these 20 runs, so it still has to prove
itself on new ones. [All five step rules](docs/05-evaluation.md#-was-the-way-right-too)

### Finding the right guide

The guide search got 26 new questions. One version compares words, the other one compares the meaning:

<!-- search:start -->
<table>
<tr>
<th width="280" align="left">Search</th>
<th width="280" align="left">Finds the right runbook</th>
<th width="280" align="left">Says 'no evidence' when none fits</th>
</tr>
<tr>
<td>By words</td>
<td>3 of 18</td>
<td>8 of 8</td>
</tr>
<tr>
<td>By meaning</td>
<td>5 of 18</td>
<td>8 of 8</td>
</tr>
</table>
<!-- search:end -->

Both miss most of the guides. This is the weakest part of the project. The search by meaning is not clearly better, so
the AI still uses the simple one.

Every single case, the mistakes and the limits of this test: [evaluation](docs/05-evaluation.md)

<br>

## 🔧 Tools I used

Each tool has one job here:

<table>
<tr>
<th width="280" align="left">Tool</th>
<th width="560" align="left">Why it is here</th>
</tr>
<tr>
<td><a href="https://www.python.org/">Python</a></td>
<td>The language of the whole project.</td>
</tr>
<tr>
<td><a href="https://github.com/modelcontextprotocol/python-sdk">MCP Python SDK</a></td>
<td>Connects the AI with the six tools in a standard way.</td>
</tr>
<tr>
<td><a href="https://github.com/ollama/ollama">Ollama</a> with <a href="https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507">Qwen3</a></td>
<td>Runs a small AI model on your own computer. No costs, and no data goes out.</td>
</tr>
<tr>
<td><a href="https://docs.pydantic.dev/">Pydantic</a></td>
<td>Checks that every answer of the AI has the right shape.</td>
</tr>
<tr>
<td><a href="https://flask.palletsprojects.com/">Flask</a></td>
<td>Shows the web page.</td>
</tr>
<tr>
<td><a href="https://www.sqlite.org/">SQLite</a></td>
<td>Remembers every "agree" and "disagree".</td>
</tr>
<tr>
<td><a href="https://docs.docker.com/get-started/">Docker</a></td>
<td>Starts everything with one command.</td>
</tr>
<tr>
<td><a href="https://docs.pytest.org/">pytest</a> and GitHub Actions</td>
<td>Test the project after every change.</td>
</tr>
</table>

<br>

## 🚀 Try it yourself

You need [Docker](https://docs.docker.com/get-started/get-docker/). The page opens with saved answers of the real AI, so
you need no account and no key.

```bash
git clone https://github.com/rubak714/opslens-mcp-incident-copilot
cd opslens-mcp-incident-copilot
docker compose up -d --build --wait
```

Then open <http://localhost:8000>.

<details>
<summary>🤖 Ask the AI live</summary>

<br>

The model is about 2.5 GB. One answer takes one to two minutes on a computer without a graphics card.

```bash
docker compose --profile model up -d
docker compose exec ollama ollama pull qwen3:4b-instruct  # not tested yet, see the evaluation page
```

</details>

<details>
<summary>🐍 Start it without Docker</summary>

<br>

You need Python 3.13.

```bash
python -m venv .venv
source .venv/bin/activate               # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m opslens.web
```

This collects the facts for one problem, without AI:

```bash
python -m opslens.client incident INC-001
```

</details>

<details>
<summary>🔬 Look at the tools with the official MCP Inspector</summary>

<br>

The [MCP Inspector](https://github.com/modelcontextprotocol/inspector) knows nothing about my project. If it can use my
tools, they follow the standard. You need Node.js.

```bash
npx @modelcontextprotocol/inspector python -m opslens.server
```

![The MCP Inspector lists six tools and shows the result of one call](docs/screenshots/inspector.png)

Claude made this call on 26 December 2026. My own is still open.

</details>

<details>
<summary>🔗 Get the facts as JSON, for another program</summary>

<br>

While the app is running, this address gives the saved run, the checks and the step rules. It can only read:

```bash
curl http://localhost:8000/api/incidents/HELD-03
```

</details>

<details>
<summary>🎛 Break something and see what changes</summary>

<br>

Open [data/telemetry.json](data/telemetry.json) and find `payroll.corp.example` near the end. Change `NXDOMAIN` to
`NOERROR`. Run `python -m opslens.client incident INC-001` again. Now line 4 says that the address works, and the other
lines still say that it does not. [More about the data](data/README.md)

</details>

<details>
<summary>🧪 Run the tests</summary>

<br>

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

The tests need no AI model. The best ones to read first are in
[tests/test_my_core_logic.py](tests/test_my_core_logic.py).

</details>

<br>

## 🎓 What went wrong, and my proof

### Three real problems

These really happened while the project was built. The [debug log](docs/04-debug-log.md) has the full story.

<table>
<tr>
<th width="280" align="left">What happened</th>
<th width="280" align="left">How it was found</th>
<th width="280" align="left">What changed</th>
</tr>
<tr>
<td>The AI reported a result that it had never seen.</td>
<td>Reading every step of its first run.</td>
<td>The tool now explains where to find the address.</td>
</tr>
<tr>
<td>A problem with files got the guide for a slow computer.</td>
<td>Trying all six example problems.</td>
<td>The guide now describes the problem, not the screen.</td>
</tr>
<tr>
<td>The AI saw two facts that did not fit together, and explained it away.</td>
<td>The sixth example problem.</td>
<td>Not solved yet.</td>
</tr>
</table>

### My own part

Claude wrote the code. My part is to understand it, run it and explain it. I add a date only when it is really done.

<table>
<tr>
<th width="280" align="left">My task</th>
<th width="560" align="left">Status</th>
</tr>
<tr>
<td>Run it on my own computer</td>
<td>⬜ open. With my own screenshots.</td>
</tr>
<tr>
<td>Explain the two safety rules</td>
<td>⬜ open. Line by line, without notes.</td>
</tr>
<tr>
<td>Change one rule and its test</td>
<td>⬜ open. For example the number 50.</td>
</tr>
<tr>
<td><a href="docs/07-my-decisions.md">Make three decisions</a></td>
<td>⬜ open. With the numbers in front of me.</td>
</tr>
<tr>
<td><a href="docs/03-my-contribution.md#-part-4-the-inspector">Test the tools myself</a></td>
<td>⬜ open. With the MCP Inspector.</td>
</tr>
</table>

<br>

## 🚧 What is left

- A better search for the guides.
- An AI that says "I don't know" more often. That needs new test problems, because these 20 are used up.
- A test with people. All problems and guides were invented by Claude.

<br>

## 🙋 Who did what

I am Rubaiya. I chose this project and its frame: invented data, and tools that can only read.

**Claude, an AI assistant, wrote the code, the tests, the example problems, the guides and the first version of all
texts.** The comments in the code say "I" because I learn from them. Claude wrote them for me. ChatGPT helped me with the plan. The full list is in [AI assistance](docs/AI_ASSISTANCE.md).

<details>
<summary>📁 Folders in this project</summary>

```
opslens/      the program: tools, AI agent, fixed rules, search, web page, and the two safety rules
data/         six example problems, measurements, guides
evals/        the test: 20 problems, 26 questions, right answers, saved runs
scripts/      run the test, write the numbers into the documents, build the demo
tests/        automatic tests
docs/         problem, decisions, my part, debug log, evaluation, AI lessons, AI assistance
```

</details>

<details>
<summary>📖 Sources and licences</summary>

<br>

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) and [Ollama](https://github.com/ollama/ollama): MIT
- [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) and
  [nomic-embed-text](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5): Apache 2.0, not included here
- [Flask](https://flask.palletsprojects.com/): BSD
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills): MIT, copied into CLAUDE.md
- Example names and addresses that are reserved for this use: [RFC 2606](https://www.rfc-editor.org/rfc/rfc2606),
  [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737)

</details>

[MIT License](LICENSE)
