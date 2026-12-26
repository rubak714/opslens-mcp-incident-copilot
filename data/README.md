# 🗂️ The data

Everything here is fictional. Claude wrote all of it on 26 December 2026 as a draft.

| File | Content |
|---|---|
| `incidents.json` | what a person reported. `null` means that they did not say it |
| `telemetry.json` | what the tools can observe, one frozen picture of six services |
| `runbooks/` | six runbooks in seven files. `RB-CERT-01` has a retired version 1 and a current version 2 |
| `search_questions.json` | 16 questions for the runbook search, four of them without a runbook |

## The six incidents

| Incident | What the telemetry shows |
|---|---|
| INC-001 Payroll portal | the host name does not exist in DNS |
| INC-002 Staff wiki | the certificate has expired |
| INC-003 Order API | a service behind it answers with HTTP 503 |
| INC-004 Report server | one process uses 97 percent CPU |
| INC-005 Password problem | nothing: the report does not name a system |
| INC-006 File share | one check says up, another one says down |

They carry `"draft": true` until Rubaiya has rewritten them:
[how to do that](../docs/03-my-contribution.md#-part-1-the-six-incidents)

## Two rules

- `level` in an alert was set by the fictional monitoring. It is not the severity of the incident.
- Host names end with `.example` and addresses come from 192.0.2.0/24. Both are reserved for documentation.
