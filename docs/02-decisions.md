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
