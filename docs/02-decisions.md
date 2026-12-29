# 🧠 Decisions

## Made by Claude, not yet reviewed by Rubaiya

All from 26 December 2026.

### 1. A real MCP server in a second process

**Alternatives:** call the Python functions directly, which is shorter and faster.

**Choice:** MCP over stdio. Any MCP client can use the tools, and the list of what is possible is in one
place, separate from the program that asks.

**Price:** a second process, a dependency, and answers that have to be turned into JSON and back.

**Reconsider when:** only one program will ever use these tools.

### 2. No separate SupportDesk project

**Alternatives:** the project plan had a second project that finds answers in IT runbooks.

**Choice:** its core idea lives here as `search_runbooks` and `get_runbook`: citations, versions, and an
honest "no evidence".

**Price:** the runbook collection is small, with six topics instead of the planned fifteen.

**Reconsider when:** the search becomes a topic of its own, for example with hundreds of documents.

### 3. "No evidence" is a result, not an error

**Alternatives:** always return the best match, or raise an error.

**Choice:** at least two words must be shared, otherwise the answer is `no_evidence`. An error would mean
that the search failed. Here it worked, and the answer is that nothing fits.

**Price:** two is a simple limit. It refuses short questions, and two general words can still be enough
for a wrong match.

**Reconsider when:** there are questions that were not written by the author of the runbooks.

### 4. The server does not judge

**Alternatives:** a tool like `diagnose(service_id)`.

**Choice:** tools only return observations. Otherwise the later model would repeat an answer that was
already in the data, and nobody could see whether it can investigate.

**Price:** the caller has more work.

### 5. A local model

**Alternatives:** a hosted model, which is faster and probably better.

**Choice:** Qwen3 with 4 billion parameters through Ollama. No key, no costs, and incident data stays on the
computer, which matters to a company.

**Price:** one to two minutes for one incident without a graphics card, and more wrong answers.

**Reconsider when:** a company already has an approved provider. Only `opslens/model.py` would change.

### 6. A plain loop instead of an agent framework

**Alternatives:** LangGraph or a similar library.

**Choice:** about 20 lines in `opslens/agent.py`. Everybody can read where a request is stopped.

**Price:** no ready-made parts for pausing, or for several agents.

**Reconsider when:** a person should approve steps in the middle of a run.

### 7. OpsLens has its own list of allowed tools

**Alternatives:** trust the list that the server offers.

**Choice:** a second list in the agent. If somebody adds a tool that restarts a service, the agent cannot
use it. A [test](../tests/test_agent.py) tries exactly that.

**Price:** a new tool has to be added in two places.

### 8. Fixed rules as the opponent

**Alternatives:** show only the results of the agent.

**Choice:** four fixed rules get the same observations. Without this comparison, nobody can say whether the
model is worth its time.

**Price:** the comparison can turn out badly for the model. It stays on the page anyway.

### 9. The search by meaning is measured, but not used

**Alternatives:** give it to the agent, because it sounds more modern.

**Choice:** keep the word search. On [26 new questions](05-evaluation.md#-the-runbook-search), the search by meaning
found two runbooks more. That is too little to prove anything.

**Price:** both searches miss most runbooks, so this stays the weakest part.

**Reconsider when:** there are more runbooks and more questions to choose a better limit.

### 10. A review is only added, never changed

**Alternatives:** one opinion for each answer, which the next person overwrites.

**Choice:** every opinion stays, with its time. If two people disagree, that is worth knowing.

**Price:** there are no names, because the app has no login. It should only run on one computer.

### 11. Plain rules for the two safety checks

From 29 December 2026.

**Alternatives:** ask a second AI if the sources are real and how serious the incident is.

**Choice:** two short functions. The same facts always give the same answer, and everybody can read why.

**Price:** the limit of 50 people is a guess. The citation check sees an invented source, but not a real source that proves
something else. An answer without any source fails, even if "unknown" is right.

**Reconsider when:** a real team says how it sorts its incidents.

## Made by Rubaiya

Open. The project plan asks for three of them. A copy of these lines for each one is enough:

```text
Date:
Problem:
Options:
Choice and reason:
Price:
When I would reconsider:
```
