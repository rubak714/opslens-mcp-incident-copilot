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

## Rubaiya

Open.
