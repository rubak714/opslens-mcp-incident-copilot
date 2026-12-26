---
runbook_id: RB-DNS-01
title: Host name cannot be resolved
version: 1
status: current
---

## Symptoms

The browser says that the server cannot be found or that the name could not be resolved. Other websites open
normally. A DNS query for the name returns NXDOMAIN.

## Safe checks

1. Query the name and note the result. NXDOMAIN means that the name does not exist for this resolver.
2. Query a second name in the same zone. If it works, the resolver and the zone are reachable.
3. Ask whether a DNS record was changed or removed recently.

## Hand over

Hand over to the DNS team with the name, the result and the time of the query. Do not add a record or edit a
hosts file as a workaround.
