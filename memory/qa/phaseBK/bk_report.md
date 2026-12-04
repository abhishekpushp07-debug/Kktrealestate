# phase-bk: Booking numbers without gaps (REQ-1079…1089, Q-213…218, JRN-595…604)

**Built in:** the worktree `/root/bkwt` (first `/tmp/bk`; a container restart wiped `/tmp` at 07:32, commits were safe on branch `bk`), branch `bk` from `phase-release-6` (53377cd), tagged `phase-bk`. `/app` was not touched (frozen at phase-release-6).
**Labs:** run only on scratch copies. Lab tools bind `DB_NAME` before importing and refuse the preview DB. The preview was read exactly once (a mongodump into `kkt_bk_src`) and never written. Evidence is in `/root/bk_gate`.

## The fix (REQ-1079…1083)
- **The booking insert takes the number** (`services/booking_series.py`).
  - It is the **last write of the booking's unit of work**: after the flat claim, the status counts, parking and co-applicants, with other charges computed into the row first.
  - Number = the company's `booking_number` counter + 1 for the FY, stepping over any number already saved.
  - The same per-company counter, format, prefix and padding are used (`BK-2627-0314`). No existing booking is renumbered.
  - A new unique index `booking_number_unique` on (company, booking_number) makes the saved row the allocation. Existing data has no duplicates (checked on preview, volume, R5 copy and lab copies).
  - The counter only moves forward (`$max`) after the save is certain.
- **Standalone mode (no transactions).** A concurrent winner of the same number gives a DuplicateKeyError, so the save takes the next one (as receipts do).
  - A 409 or validation refusal happens before the insert, so it never takes a number.
  - A server error inside the unit of work happens before the insert (it is the last write), so the compensations undo the claim and nothing is numbered.
  - **No gap can arise in standalone** from 409s, refusals or errors before the insert.
  - The one remaining standalone window is a process crash in the microseconds between the insert and the end of the request. The booking then exists with its number (it is not a gap).
- **Transaction mode.** A clash with another open booking is a write conflict, and `@transactional` retries the whole booking.
  - Within one server process, bookings of the same company are queued: one save at a time per company, held only for the unit of work. They wait for the next number instead of aborting each other.
  - Without this queue, a burst of 25 same-company saves gave 500s after 4 attempts. With it, 0 conflicts and 0 errors. With 2 server copies on one database: 334 cross-copy conflicts, all retried, 0 errors.
- **Moved out of the unit of work:** KYC file linking (`link_on_booking`) now runs right after the commit. It never was in the transaction (it wrote without the session).
- **Unchanged:** receipts and every other series. The booking response, format and display are the same.

## Proofs
| Check | Result |
|---|---|
| Q-213 gaps: 10 bursts × (20 flats + 5 on 1 flat), 2 companies at once (TS7404 + TS7505), standalone | 261 + 261 saved, **0 gaps**, 0 duplicates; 40 + 40 refusals, all `409 FLAT_NOT_AVAILABLE` |
| Q-213, replica-set (transactions) | the same: 261 + 261 saved, **0 gaps**, 0 duplicates, 0 500s |
| Q-213, replica-set, 2 server copies on one DB | the same, **0 gaps**, 0 errors |
| Control: Release 6 under the same lab (replica-set) | 40 + 40 **gaps** (every lost race burnt a number) |
| Q-214: 50 concurrent saves on 50 different flats, per company (in the same lab) | 0 duplicates, 0 gaps |
| Q-215 double sale | 0 flats with more than one active booking |
| JRN-597: a refused booking (422) then a valid one | the valid one got exactly the next number (both companies, both modes) |
| JRN-598: server error after the flat claim (in-process, number step made to fail), standalone | 500; no booking row, flat Available again, counter unchanged (313 → 313); next booking BK-2627-0314 = expected |
| JRN-598, replica-set | 500; nothing left behind; counter 306 → 306; next BK-2627-0307 = expected |
| Q-216 booking-save speed vs Release 6 (volume data, 24 rounds × 10 saves, 5 runs) | interleaved runs (3, 4, 5): p95 **+1.7 %, −1.1 %, −1.1 %** (server-side −0.9 %, +0.4 %). The p50 swings between runs (+17 %, +20 %, +2 %) follow machine noise; the measured added work is about 4 ms per save (2 finds + 1 update). The first two runs measured the builds one after the other, not interleaved; their p95 came out +23 % and +16 %, which is machine noise. |
| Q-217 KKT harness vs phase-release-6 | 384 responses, 0 differences, 0 added fields (9 lists differ only in order, where sort keys tie) |
| Q-217 FIN golden vs phase-release-6 | 396 responses, 0 differences, 0 added fields |
| Q-218 isolation proof (scratch copy of preview, BK build) | PASS: 374 GET routes, 100 % coverage, 0 leaks, 0 5xx, own signed links open, moved `c=` refused |
| `/api/openapi.json` | 200 (733 KB) |
| Full suite, standalone (4 shards × 1 worker, full proof on) | 1569 passed, 0 failed (348 · 464 · 348 · 409); Q-96 identical |
| Full suite, replica-set (4 shards × 1 worker, full proof on) | 1571 passed, 0 failed (350 · 464 · 348 · 409); Q-96 identical |

## Suite notes
- Both story tests (`test_story_logic.py`) pass in both modes. `test_f5_project_statement_needs_project` did not fail this time.
- First standalone run had 3 failures, none from BK:
  - 2 in shard 2: the new worktree had no `frontend/node_modules`, so the prettier/build checks could not run. Linked to `/app/frontend/node_modules`, reran: 464 passed.
  - 1 in shard 1: `test_connection_matrix` "waiver approved then cancelled" saw bookings 35 → 36. Its setup booking reached the home-trends read model after the baseline was taken, while the machine was loaded. Passed alone (1 passed, 4 min 37 s), in the replica-set run, and on the standalone rerun of shard 1 (348 passed). This is a timing flake in the test's settle wait, not a number issue.
- Replica-set shard 4 was cut off by the container restart and rerun: 409 passed.

## Story checks (REQ-1088)
- `tools/story_logic_check.py` now limits the chronology check and the "no gaps inside one rebuild" check to the home company (KKT's demo story).
- A tester-made company is not part of the demo rebuild. Its new bookings are proven gap-free by the Q-213 lab instead.
- Preview data was left alone; TS5325's three old holes (26, 27, 30) stay as history.

## Number series audit (REQ-1089)
See `number_series_finding.md`.
- **Burnt by a refusal or race today:** demand (duplicate raise), credit note (approve race), site visit (slot full), project code. Fix these next.
- **Burnt by a server error only:** customer, lead, refund, waiver, service request.
- **Already safe:** receipt, tax invoice, P5 receipt.
- Only bookings were fixed in this pocket.
