# Phase 3IR: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`. All earlier journeys stay valid.

- **JRN-230** Foreign site gets nothing
  - steps: Send `OPTIONS /api/health` and `GET /api/health` with `Origin: https://evil.example` (preflight with `Access-Control-Request-Method: GET`).
  - expected: Neither response carries any `Access-Control-*` header; the app's own origin still works normally.
- **JRN-231** Health shows the pool
  - steps: `GET /api/health`.
  - expected: Shows pool max 40 and min 2 (defaults), transaction mode, no secrets.
- **JRN-232** Transaction mode never silently lost
  - steps: Start a backend against a replica set whose first answer is delayed past the detection timeout.
  - expected: The process ends up in transaction mode after a retry; until then System Health / health say "not confirmed yet"; with the expected-mode flag on, readiness is not-ready until confirmed.
- **JRN-233** Redis budget holds across servers
  - steps: Two processes spend the daily Redis budget together.
  - expected: Total commands stop within 1 % of the cap; figures keep coming from Mongo after the cap; System Health shows "daily budget reached".
- **JRN-234** Long money operation keeps its lock
  - steps: Simulate a guarded booking operation that runs longer than half the lease.
  - expected: The lease is renewed; a second operation on the same booking waits / is refused as today; System Health shows the slow-operation warning.
- **JRN-235** Oversized report is visible
  - steps: Force a report result above the shared-cache size limit.
  - expected: The report still opens with correct figures; System Health lists it as too large to keep ready.
- **JRN-236** Index clean-up is safe
  - steps: Compare index lists before / after; run the explain checks and the 50-report perf.
  - expected: Only proven prefix duplicates dropped; every hot / report query still uses an index (0 collection scans); System Health lists 0-access indexes with counts.
- **JRN-237** No stuck holds
  - steps: Try to put a flat on Hold without an expiry (API); run the nightly integrity check on a copy that has one.
  - expected: Write refused with a clear message; the check lists the flat on System Health; seeders no longer create such holds.
- **JRN-238** Backup off the cluster restores
  - steps: Run the nightly backup; confirm the copy in Object Storage; restore it onto a scratch DB; run tieout.
  - expected: Copy exists with size and time on System Health; restored DB tie-outs identical to the source (0 differences).
- **JRN-239** Audit growth explained
  - steps: Read the audit action breakdown in the 3IR report.
  - expected: Top actions by count named; any duplicate technical writes stopped with a test; no history row deleted.
- **JRN-240** Gates hold
  - steps: Full suite both modes; equivalence; tieout preview/medium/volume; Elite perf 3 runs ± Redis.
  - expected: 0 failed; 0 differences; create booking ≤ 259 ms p95 in every run; all other 3I budgets met.
