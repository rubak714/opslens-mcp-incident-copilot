# 📊 Evaluation

## What was measured

The runbook search with 16 questions from `data/search_questions.json`, on 26 December 2026 by Claude.
Repeat it with `python -m scripts.check_search`.

| Question | Result |
|---|---|
| Right runbook comes first | 10 of 12 |
| Right runbook among the first three | 10 of 12 |
| Says "no evidence" when no runbook exists | 4 of 4 |

Both misses are the same kind. The user describes the problem in words that the runbook does not contain:

| Question | Expected | Found |
|---|---|---|
| The machine is crawling and the fans are loud | `RB-CPU-01` | no evidence |
| I can't log in, it rejects my credentials | `RB-ACCOUNT-01` | no evidence |

The search says "no evidence" here instead of offering a wrong runbook. For a support tool that is the
better way to fail, but it is still a miss.

## How far to trust it

- 16 questions are few. One question more or less changes the picture.
- Claude wrote the questions and the runbooks, so they share a vocabulary. Real users would score lower.
- The questions were written before the first run and not changed afterwards. But one runbook text was
  changed after a [wrong match](04-debug-log.md) in an incident, so the search has seen its test cases.

## Not measured yet

Whether a model finds the right cause, how long it needs, and how often it cites something it never saw.
There is no model yet. For that, the plan asks for 20 new incidents that nobody has used for development.
