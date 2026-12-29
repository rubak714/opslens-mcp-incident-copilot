# 🐞 Debug log

Only problems that really happened. The name says who found it.

## 26 December 2026, Claude: a file share with a CPU problem

**Expected:** no runbook fits INC-006, the file share with contradicting observations.

**Observed:** the search offered `RB-CPU-01`, the runbook for high CPU usage.

**Cause:** the shared words were `monitoring`, `page` and `show`. The report said "the monitoring page
shows", and the runbook said "monitoring shows high CPU usage". Both spoke about the screen and not about
the problem.

**Tried first:** a higher limit. It did not help. INC-006 shared three words with the wrong runbook, and
INC-005 shares only two with the right one.

**Change:** the runbook now describes the symptom and not where it is displayed. A test keeps this sentence.

**What is left:** other sentences can still match by accident. A word search cannot see the difference.

## 26 December 2026, Claude: the model reported a DNS result that it never saw

**Expected:** for INC-001 the model asks for the DNS check and reads `NXDOMAIN`.

**Observed:** it invented the host name `payroll-portal.example.com`, and the server refused the request.
The final answer still said that the DNS query had returned `NXDOMAIN`. The word came from the runbook.

**Cause:** the model asked for the status and the DNS check in the same turn, before it knew the host name.

**Tried first:** a sentence in the instructions. The model made up the same name again.

**Change:** the description of the tool input now says where to copy the host name from. In the next run the
name was right and the result was really seen.

**What is left:** a plausible sentence proves nothing. A cited ID can be compared with what the tools
returned, and that is the job of the [citation check](03-my-contribution.md#-part-3-the-citation-check).

## 26 December 2026, Claude: the model cites a runbook by a name that no tool gave it

**Observed:** for INC-004 the model cited `RB-CPU-01`. The tools return `RB-CPU-01@v1#2`, with version and
section.

**Not changed at that time.** Since 29 December, a check compares every citation with what was really seen.

## 26 December 2026, Claude: a contradiction that the model explains away

**Expected:** `unknown` for INC-006, because one check says up and another one says down.

**Observed:** `other`. The text names the contradiction, and then decides that the alert must be wrong.

**Tried twice:** clearer instructions. The answer stayed the same.

**Not solved.** The instructions were frozen after that, and the held-out incidents ran with them.

## Rubaiya

Open.
