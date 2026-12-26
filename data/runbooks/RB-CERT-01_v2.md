---
runbook_id: RB-CERT-01
title: Certificate warning in the browser
version: 2
status: current
---

## Symptoms

The browser shows a security warning, says that the connection is not private, or reports an expired
certificate.

## Safe checks

1. Read the end date of the certificate and compare it with the current time in UTC.
2. Check that the clock of the user's computer is right. A wrong clock causes the same warning.
3. Check that the name in the certificate is the name in the address bar.

## Hand over

Hand over to the web team with the host name and the end date. Do not ask the user to continue past the
warning.
