# ✋ My contribution

Three parts of OpsLens are reserved for me, Rubaiya. Claude prepared the places and wrote no solution.
An entry gets a date only after I have done it.

| Part | Where | Status |
|---|---|---|
| [1. The six incidents](#-part-1-the-six-incidents) | `data/incidents.json` | drafts by Claude |
| [2. The severity rule and its tests](#-part-2-the-severity-rule) | `opslens/severity.py` | open |
| [3. The citation check and its tests](#-part-3-the-citation-check) | `opslens/evidence.py` | open |
| [4. My own run with the Inspector](#-part-4-the-inspector) | table below | open |

## 📝 Part 1: the six incidents

Rewrite `title` and `description` the way people really report such problems, from what I know. No real
company, person or system may be recognisable.

1. Change one incident and set its `"draft"` to `false`.
2. Run it, for example `python -m opslens.client incident INC-001`.
3. Look at the runbook search. Did my words still find the right runbook? If not, that is a finding for the
   [debug log](04-debug-log.md), not a mistake.

## 🚦 Part 2: the severity rule

`severity(incident, status)` gets the report and the observed status, and returns a level as text. The
fields are in `opslens/schemas.py`. The app and the client show the result as soon as the function returns something.

Questions to decide first, on paper:

- Which levels are there, and what does each one mean for the person who gets the incident?
- Which of the fields matter, and which one is the strongest?
- What happens when `people_affected` or `work_blocked` is `None`? Unknown is not the same as zero or no.
- What happens when `status` is `None`?
- The user says that everything is blocked and the status says `up`. Who wins?

Then write the expected level for each of the six incidents **before** writing the function. These are the
first tests.

## 🔗 Part 3: the citation check

`valid_citations(cited_ids, collected_ids)` answers one question: does a statement only cite what the tools
really returned? The app shows the result next to every answer of the model, and says "not
checked" until this function exists.

Questions to decide first:

- What should happen when an answer cites nothing at all?
- Does the same ID twice matter? Does `ev-files-dns` count as `EV-FILES-DNS`?
- An ID can be real and still not support the sentence. What does this check **not** prove?

When it works, run `python -m scripts.report`. It counts how many of the recorded answers pass and writes the
number into the README. Until then, one test about these numbers fails on purpose.

## 🧪 How a test looks

An example on a different topic, a ticket for a bus:

```python
import pytest

from bus import ticket_price


@pytest.mark.parametrize("age, price", [(5, 0), (6, 2), (17, 2), (18, 3)])
def test_price_changes_at_the_right_birthday(age, price):
    assert ticket_price(age) == price


def test_a_negative_age_is_refused():
    with pytest.raises(ValueError):
        ticket_price(-1)
```

The interesting values are at the borders. My tests go into `tests/test_my_core_logic.py`. Then I delete the
placeholder there, and run `pytest tests/test_my_core_logic.py`.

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
