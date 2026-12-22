# Phase ORD5: no read-order dependence in the remaining list engines (release 12.2.11)

Source: memory/qa/phaseORD5/ord5_report.md (probe), orchestrator decision 2026-12-21 ((3) then (1)).

## Functional requirements
- REQ-1870 [always] Every list engine outside FIN / CUS that the ORD5 probe found order-only or label shall end in a total
  order (its sort keys, then a final unique tie-breaker such as booking number, group name or id), so that reversing
  the database read order changes nothing.
- REQ-1871 [always] The Home "Overdue" attention list shall be the 8 largest overdue balances, chosen in the database
  read itself: balance descending, then due date ascending (older = more urgent), then bill number; no unsorted capped
  read. Membership changes only where balances tie exactly.

## Quality requirements
```
Q-1738  Tag: ORD5.ReadOrder
        Scale: routes whose answer changes when every unsorted read is reversed (fixed routes)
        Meter: /root/ord2/ord5_probe.py (ORD5_ONLY = the fixed routes) on a fresh lab copy
        Must: 0
        Plan: 0
```
