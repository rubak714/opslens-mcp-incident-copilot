---
runbook_id: RB-HTTP-01
title: HTTP 503 from a service
version: 1
status: current
---

## Symptoms

Requests end with error 503, service unavailable. It can come and go, so that a second attempt works.

## Safe checks

1. Note how many requests fail and since when.
2. Look at the services behind this one. A 503 can be passed on from a dependency.
3. Compare the start of the errors with the first alert of each dependency.

## Hand over

Hand over to the team of the service that failed first, with both start times. Do not restart a service.
