# CLN1: preview test-data cleanup (PREVIEW DB only) · REQ-1865 · Q-1735

## Backup first
- `mongodump --gzip` of the whole preview DB, taken before any change: 37,753,328 bytes, sha256 `aa39f559…a1628b7863`.
  - Local copies: /var/lib/kkt_lab/cln1/preview_before.archive.gz and /root/cln1/preview_before.archive.gz (durable).
  - Off-box: Supabase bucket `kkt-devbackup`, `preview/cln1-db/20261221T1113Z-before/part000` + manifest.json. It was
    read back and the sha256 matched. The copy sits outside the OB2 stamp prefix, so OB2's partial-stamp cleanup
    leaves it alone. OB2's stamp list is still just `20261221T110021Z`.
  - Restore: `mongorestore --gzip --archive=… --drop`.
- An "after" dump is kept too (/var/lib/kkt_lab/cln1/preview_after.archive.gz).

## What was removed (only through the app's own paths, as the Owner on the preview server)
| record | path | result |
|---|---|---|
| KK0001 "tscheck-a6 Project" (empty: 0 towers, 0 flats, 0 bookings, 0 money) | `PATCH /api/projects/{id}` `is_active: false` (the app's archive) | 200 |
| 25 KK0001 `tscheck*` leftover sign-ins from old test runs (random suffixes; not named in test_credentials.md, tests/ or e1_tests/) | `PATCH /api/users/{id}` `is_active: false` | 25 × 200 |

Nothing was hard-deleted. No record with ledger lines was touched, so there is nothing to list under "can't be
removed cleanly".

## Kept on purpose (testers rely on them)
- **tscheck-a4 Tower** (KK0001 Shree Ganesh Heights, 4 Available flats, no bookings): expected by
  `e1_tests/test_tscheck_a4_prj45.py`.
- **ZZ App Test bookings BK-2627-3375…3381** (KK0001 Tower C): the app e2e uses BK-2627-3379, along with the lab phone
  link kit.
- **Tester companies**: TS7101, TS7202, TS4821, TS5932, TS5325 and the other tscheck companies. Their projects
  ("tscheck 4821 / 5932 Project", "tscheck MC4 Heights" with BK-2627-0014 / 0015 and 39 bookings) and owner sign-ins
  are all in test_credentials.md.
- 13 KK0001 `tscheck*` sign-ins named in test_credentials.md / tests.
- test_credentials.md: nothing it names was removed, so no update was needed.

## Before / after
| check | before | after |
|---|---|---|
| KK0001 active projects (/projects count) | 5 | 4 (tscheck-a6 archived) |
| KK0001 active users | 93 | 68 |
| tieout on a copy of each dump (12.2.7) | 581/581 PASS | 580/580 PASS. The one row fewer is the archived project's own "TSA6 banner == raw flats" tie (0, 0) |
| FIN-1 / FIN-2 company totals (Owner, copy of each dump) | — | **identical** (every totals field equal; 200 / 200) |
| **Q-1735**: non-test records changed (document hashes, whole DB, before vs after) | | **0 business records**. Changed besides the 26 targets: the Owner's own sign-in stamp (users 1) and live system / derived rows the preview server rewrites every minute (job_runs, locks, cache_stamps, read_model_marks, monthly_buckets, project_summaries, dashboard_snapshots, settings). Added: the cleanup's own audit / login / session rows. Removed: none |
