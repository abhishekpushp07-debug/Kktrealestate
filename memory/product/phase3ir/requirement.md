# Phase 3IR: Independent review fixes — architecture, database, server, caches

Version: phase-3IR. Runs after 3I closed (backend tree `b5e4819`), before 3J. Owner 2026-11-20 night: "architecture, database, server, Redis, caches, canonical forms, lightning speed … a good audit report from new independent reviewers". Sources: `/app/memory/qa/independent_review/architecture_review.md` (88/100, ARC-01…05), `/app/memory/qa/independent_review/database_review.md` (82/100, DB-01…05), tester `/app/e1_test_reports/iteration_18.json` (8 pass / 2 fail). Owner money rules (HANDOFF §3 §5 §10) unchanged. Multi-company items (DB-02) stay in Phase 4.

## Goal
Close every evidence-backed finding the independent reviewers and tester raised that is not Phase 4, with a test that fails before and passes after, without changing any figure, rule or wording, and keep all 3I budgets.

## Functional requirements
### Server
- REQ-425 [unwanted] If a CORS preflight (OPTIONS) comes from an origin that is not allowed, then the system shall answer it with no `Access-Control-*` header at all. (tester iteration 18)
- REQ-426 [always] `GET /api/health` shall show the database pool settings in use (max, min) without secrets. (tester iteration 18)
- REQ-427 [unwanted] If transaction support detection fails or times out at start-up, then the system shall retry it with backoff until it succeeds, and System Health and `/api/health` shall show "transaction mode: not confirmed yet" until then. (ARC-01)
- REQ-428 [optional] Where the deployment is expected to run transactions (env flag, set on live), the readiness check shall report not-ready while the process is not in transaction mode. (ARC-01, interpreted)
### Caches and locks
- REQ-429 [always] The Redis daily command budget shall be enforced across processes without overshooting the shared daily cap by more than 1 % (count reserved before use, not flushed once a minute). (ARC-03)
- REQ-430 [always] Unused / inconsistent frontend cache helpers shall be removed or made to use the same per-user query key as the rest of the app. (ARC-04)
- REQ-431 [unwanted] If a money operation holding a booking lease runs longer than half the lease, then the system shall renew the lease, and shall log a warning on System Health. (ARC-05)
- REQ-432 [unwanted] If a report result is too large for the shared cache, then the system shall record it and show it on System Health ("Report too large to keep ready: <report>"), never fail silently. (ARC-02, part)
### Database
- REQ-433 [always] Strict prefix-duplicate indexes proven unused by every query plan (e.g. `audit_logs.entity_type_1_entity_id_1`) shall be dropped through the index definition in code; indexes with 0 accesses but not prefix duplicates shall be kept and listed on System Health with their access counts for a later decision. (DB-01)
- REQ-434 [unwanted] If a flat is on Hold without a future expiry, then the system shall refuse that write at the service layer and the nightly integrity check shall list any such flat on System Health; existing ones on test datasets are fixed in the seeders. (DB-03; no expiry is invented on real data)
- REQ-435 [always] A full backup shall be copied off the database cluster to Emergent Object Storage after each nightly backup, and a restore drill onto a scratch database shall prove it restores with identical tie-outs. (DB-04)
- REQ-436 [always] The audit-log growth shall be explained by an action breakdown in the report, and any purely technical noise rows that are not history (e.g. duplicate writes of the same event) shall stop being written; history is never deleted (owner rule). (DB-04, interpreted)
- REQ-437 [always] The demand unique-sequence index shall enforce for every integer type; seeders shall not date a bill before its booking; collection metadata counts shall be refreshed after rebuilds. (DB-05)
### Speed
- REQ-438 [always] Create booking p95 shall be ≤ 259 ms in every one of 3 runs with and without Redis. (3I open item)

## Quality requirements
```
Q-64  Tag: Money.NoDrift
      Scale: differences in any report / screen figure before vs after this phase
      Meter: equivalence 438 requests × 3 DBs + tieout preview/medium/volume
      Must: 0
      Plan: 0
Q-65  Tag: Security.CORS
      Scale: Access-Control-* headers returned to a disallowed origin (GET + preflight)
      Meter: test + curl
      Must: 0
      Plan: 0
Q-66  Tag: Ops.Restore
      Scale: tie-out differences after restoring the off-cluster backup onto a scratch DB
      Meter: restore drill
      Must: 0
      Plan: 0
Q-67  Tag: Perf.Gates
      Scale: 3I budgets missed (50 reports ≤ 300, hot ≤ 200, writes 111/259/526)
      Meter: tools/perf_budget.py Elite shape, 3 runs ± Redis
      Must: 0
      Plan: 0
```
