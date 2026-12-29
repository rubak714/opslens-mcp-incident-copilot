# ✋ My contribution

**Who wrote what:** Claude wrote the code, also the two safety rules and their tests (29 December 2026). At first I had
reserved them for myself. Then I decided to learn from finished code first. An entry below gets a date only after
I have done it.

| My step | Where | Status |
|---|---|---|
| [1. Rewrite the six incidents](#-part-1-the-six-incidents) | `data/incidents.json` | open |
| [2. Explain and change the severity rule](#-part-2-the-severity-rule) | `opslens/severity.py` | open |
| [3. Explain the citation check](#-part-3-the-citation-check) | `opslens/evidence.py` | open |
| [4. My own run with the Inspector](#-part-4-the-inspector) | table below | open |

## 📝 Part 1: the six incidents

Rewrite `title` and `description` the way people really report such problems, from what I know. No real
company, person or system may be recognisable.

1. Change one incident and set its `"draft"` to `false`.
2. Run it, for example `python -m opslens.client incident INC-001`.
3. Look at the runbook search. Did my words still find the right runbook? If not, that is a finding for the
   [debug log](04-debug-log.md), not a mistake.

## 🚦 Part 2: the severity rule

`severity(incident, status)` returns `critical`, `high`, `medium`, `low` or `ask first`. The comments in the file say why
each line is there. I am done when I can answer these questions without looking:

- Why does the rule ask for blocked work before it asks for the number of people?
- What happens when nobody knows how many people are affected?
- The user says that everything is blocked and the status says `up`. Who wins, and why?

**Then I change something:** I choose another number for `MANY_PEOPLE`, first in the tests and then in the rule. I write
down which test failed and what it said.

## 🔗 Part 3: the citation check

`valid_citations(cited_ids, collected_ids)` answers one question: did the tools really return everything that the answer
names? My questions:

- Why does an empty list need its own line?
- Why is `ev-1` not the same as `EV-1` here?
- An ID can be real and still not support the sentence. What does this check **not** prove?

## 🔬 Part 4: the Inspector

Start it with `npx @modelcontextprotocol/inspector python -m opslens.server`, connect, and open "Tools".

| What to do | Date | What I expected | What I saw |
|---|---|---|---|
| Call `get_dns_check` with `payroll.corp.example` | | | |
| Call it with `github.com` and explain the answer | | | |
| Call `get_runbook` for `RB-CERT-01`, first without a version, then with version 1 | | | |
| Change one value in `data/telemetry.json`, reconnect, and call the tool again | | | |

## 🗒️ Contribution card

One copy for each milestone, filled in only after it happened.

```text
Date and milestone:
The user problem I chose:
What I understood before implementation:
My decision and why (alternative considered):
Python function/test I wrote or reconstructed myself:
AI tools used and what they assisted with:
Command I ran:
Expected vs observed output:
What failed or surprised me (if anything):
What I changed and why:
Actual measurements and sample count:
Link to real commit, CI run or screenshot:
What I can now explain without AI:
What I still need help learning:
```
