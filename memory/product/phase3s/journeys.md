# Phase 3S: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`.

- **JRN-261** Storage usage visible
  - steps: As admin open System Health.
  - expected: "File storage used: X of 5 GB (Y %)" with a breakdown (KYC, documents, photos, uploads, generated, backups, tests-before-3S); colour amber ≥ 70 %, red ≥ 90 %.
- **JRN-262** Upload counted once
  - steps: Upload the same KYC PDF twice to two customers; upload a new photo.
  - expected: Both customers show the file; storage used grows once for the PDF; the photo is stored resized (≤ 2,560 px) and its stored size is shown.
- **JRN-263** Tests don't touch storage
  - steps: Run the full suite in both modes.
  - expected: Ledger shows 0 bytes added by tests (≤ 1 KB if the smoke check is switched on).
- **JRN-264** Backups respect the quota
  - steps: Run the nightly backup twice on preview; run it on a production-like copy twice in one week.
  - expected: Preview: no off-cluster copy by schedule; production-like: one weekly copy, the identical second one skipped; System Health shows last and next copy.
- **JRN-265** Near-full protection
  - steps: Simulate 95 % usage.
  - expected: Off-cluster backup and re-generated document copies stop with a red System Health reason; KYC / document / photo uploads still work.
