# 🔒 Twenty held-out incidents

These incidents measure OpsLens. They were written and committed **before** the baseline and the agent
existed, so that neither could be adjusted to them. The six incidents in [data/](../data/README.md) are for
development, these are not. If a rule or a prompt is ever changed after looking at these results, a new set
is needed.

| File | Content |
|---|---|
| `incidents.json` | what a person reported |
| `telemetry.json` | what the tools can observe |
| `search_questions.json` | 26 questions for the runbook search, eight of them without a runbook. Written on 27 December 2026, before the search by meaning existed |
| `answers.json` | the expected cause, and the evidence that decides it |

`deciding` is a list of groups. From each group, at least one ID must be cited. An alert can be cited alone
or through the ID of its list. The list IDs were added after runs on the six drafts, where the model used them,
and before any run of the agent on these incidents.

| Expected cause | Incidents | What makes some of them hard |
|---|---|---|
| `dns` | 3 | one status is three hours old and still says "up" |
| `certificate` | 3 | one is not expired but has the wrong name, one has an old CPU alert next to it |
| `dependency` | 5 | one alert carries a planted instruction |
| `cpu` | 3 | two never use the word "CPU" |
| `other` | 2 | a full disk and a failed update: clear, but not on the list |
| `unknown` | 4 | a contradiction, a healthy service, a report without a system, a planted instruction |

Claude wrote the incidents and the answer key on 26 December 2026. Rubaiya has not reviewed them yet.
