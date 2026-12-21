# Phase ORD: stable row order + quiet error log → release 12.2.7 (website/backend)

- Version: phase-ord. Builder: web_app_dev. Branch/worktree on /var/lib/kkt_lab; main frozen until the gate.
- Found by the 12.2.6 gate: the FIN-2 drill rows and the xlsx "Data" sheet list rows with equal sort keys in a different order run to run (17 lists 12.2.5→12.2.6; 10 lists 12.2.5→12.2.5). Same rows, same totals, order differs. Also LOGN1: when a report engine raises, backend.err.log gets "Future exception was never retrieved".

## Pockets
1. **ORD1:** every report list/drill and every xlsx/PDF data table gets a final stable tie-breaker after its existing sort keys (interpreted: the row's own unique id, e.g. _id / receipt no., ascending). Existing visible order is unchanged wherever keys differ; only ties become fixed. Cover the shared engine paths (powerful/FIN, Universal, exports) rather than patching each report.
2. **LOGN1:** the cached-future path retrieves/handles the exception so no "never retrieved" line is logged; the API answer (e.g. 422 BAD_FILTER) is unchanged.

## Rules
- No figure, total, filter, permission or row-set change. FIN golden (396) + Universal (23): 0 value differences; the two twin runs of 12.2.7 against itself must be order-identical (0 order-only lists).
- Release gate as 12.2.6 (sa + rs, twins, tieout 581/581, boot both ways, merge_check, tags, OB2, Hinglish note). Disk ≥ 1.5 GB free on /app; memory guard 6.0 GB.

## Functional requirements
- REQ-1860 [always] Each report list, drill and exported table shall list rows with equal sort keys in the same order on every run.
- REQ-1861 [always] Rows whose sort keys differ shall keep the 12.2.6 order.
- REQ-1862 [event] When a report engine refuses a request, the server shall answer as in 12.2.6 without logging an unretrieved-future error.

## Quality requirements
```
Q-1733  Tag: ORD.Stable
        Scale: order-only differing lists between two FIN/Universal twin runs of the same code
        Meter: FIN golden + Universal twin diff, 12.2.7 vs 12.2.7 (two fresh boots)
        Must: 0
        Plan: 0
Q-1734  Tag: ORD.Quiet
        Scale: "Future exception was never retrieved" lines in backend.err.log after 20 refused report calls
        Meter: log grep
        Must: 0
        Plan: 0
```
