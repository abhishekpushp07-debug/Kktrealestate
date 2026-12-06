# Release-6 gate report

**Release 6 = `phase-release-5` (live) + MC3-r1 + MC3-r2 + MC4 + MC4-r1.**
- Candidate: main `7865d90` (gate scripts `tools/lab/r6_gate.sh` and `tools/lab/r6_boot.py`; evidence in `/root/r6_gate`). Tag `phase-release-6` is on the report commit.
- Company sign-up stays controlled by `COMPANY_SIGNUP_ENABLED`. The shipped value is `preview`, which means OFF on the production host.

## Verdict
**Ready to publish.** The gate found no regression against Release 5.

There is one open item for the root: two demo-story tests fail in both suites. The cause is test data a tester created in the preview, plus a **pre-existing** booking-number gap that live Release 5 already has (details below). I did not hide the failures.

## Results
| Check | Result |
|---|---|
| Full suite, standalone (4 shards × 1 worker, from scratch, full isolation proof on) | 1565 passed, 2 failed (story checks, below). Shard 4 first hit DISK_LOW: my OA0 clone had used up the /app disk. I moved the clone to /tmp, and the shard re-run showed only the 2 story failures. |
| Full suite, replica-set strict (same) | 1567 passed, 2 failed (the same 2 story checks) |
| Q-96 money checksum | IDENTICAL in both modes |
| KKT harness vs `phase-release-5` (PDF text included) | 384 responses, 0 differences, 0 added fields (8 lists differ only in order, where sort keys tie) |
| FIN golden vs `phase-release-5` | 396 responses, 0 differences, 0 added fields |
| Volume tie-outs (1500 customers) | CUS-1 1500 × 8 checks, 0 differences · Q-137/Q-151 pass · daily dues job OK |
| Isolation proof, preview (KKT, TS7101, TS7202) | PASS: 374 GET routes, 100 % coverage, 0 leaks, 0 5xx, digests unchanged, own signed links open, moved `c=` refused |
| Isolation proof, volume copy (KKT, TS7531, TS7642) | PASS: the same figures, 184,702 ownership references 0 cross-company, gapless numbering, suspend works, platform-only routes 403 |
| MC4 wording scans (scratch copy, any case) | Frontend literals: 306 files, 0 left · API: TS7505 312 routes + 79 PDF/Excel, 0 shown, 0 5xx · API: TS7404 the same · Screens: TS7303 49, 0 · Screens: TS7505 49, 0 |
| MC4 money tie-outs (5 companies) | TS7505 49/49, TS7404 45/45, TS7303 53/48, TS7101 5/0, TS7202 5/0: 0 disagree |
| Speed vs Release 5 (volume data, 24 rounds, quiet machine) | All screens within noise. p50 changes run from −4.0 % to +3.0 %; the p95 of the bookings list is +6.3 %, every other p95 is flat or better; 0 errors. (An earlier run overlapped with the boot check and is kept as `speed_overlap.*`; it showed the same picture.) |
| Boot on a live-like Release-5 copy | **PASS** (below) |
| CI build | CLEAN |
| SERVED == FRESH | `main.ec9492e3.js` = `main.ec9492e3.js` at HEAD 7865d90; `/api/health` build = HEAD |
| Deployment readiness (static) | `fail` status, but every finding is **pre-existing** in Release 5 (below) |

## Boot on a live-like Release-5 copy (`r6_boot.json`)
**Setup.** The copy is the Release-4 live-like backup. The Release-5 build boots it exactly as live did: stamping, then enforce, then sweep. That state is what is live today.
- Release 5 then restarts once as a control, to see what a plain restart writes.
- This build then boots as production would: a production host, sign-up OFF, and the stopped process's leader leases allowed to lapse first.

**What stays the same:**
- **Stamping:** stays `done`, with the identical stamp record (5,232 stamped, verified backup, the same cutover). It is not re-run. 0 company-less rows.
- **Company guard:** stays on enforce for all 112 collections, 0 on observe. The sweep is `ok` (8 runs, nothing found).
- **KKT:** its 24 screens read the same as under Release 5, wording and money included, all 200. `/auth/me` has no wording field for KKT.
- **Sign-up:** meta `enabled: false`; code, start and verify all answer 404. Companies = 1.
- **Q-96:** identical.

**Writes.** The plain Release-5 restart writes bookings, ledger entries, migrations, idempotency rows, locks, platform settings, settings, system checks, login and refresh rows, scope observations and speed samples. Release 6 writes **only** ops rows, plus one intended thing: the permission registry adds the route references of the new MC4 routes.
- `sales.booking.view` gains `GET /api/bookings/{booking_id}/cash-band`.
- `sales.booking.create` and `admin.settings.edit` gain `PUT /api/settings/bookings`.
- Nothing is removed, and no business record is written.

## The 2 failing tests (both suites): cause found, not a Release-6 change
`test_story_logic.py::test_story_chronology_zero_problems` and `::test_story_sequences_have_no_gaps_inside_one_rebuild` check the preview snapshot. The preview now holds company **TS5325** "tscheck Epsilon", created on 2026-12-03 20:18 UTC by tester iteration_72 through the API.
1. **Chronology.** Its bookings carry `booking_date` 2026-12-03, but their leads were created at 01:48 IST on 2026-12-04. The tester's script sent a UTC date; the app itself defaults to the company's business day.
2. **Gaps.** Its booking numbers 26, 27 and 30 are missing. **This is real and pre-existing.** `POST /bookings` takes the next booking number *before* the flat-claim transaction, so when two bookings race for one flat, the loser's number is burnt.
   - I reproduced it on a scratch copy: 3 concurrent bookings on one flat gave 201, 409 and 409, and left numbers 50 and 51 missing.
   - The same code is in `phase-release-5` (bookings.py line 425), so live has it today.
   - Receipts are not affected; they are numbered inside their transaction (the receipt gap-free tests pass).

**Proposed pocket for the root to decide:**
- Allocate the booking number inside the unit of work, after the flat is claimed, the way receipts are numbered.
- Scope the demo-story chronology check to the KKT story.

## Deployment readiness (static review): new vs Release 5
Every finding is in files unchanged since `phase-release-5`. The one exception is `.gitignore`, whose only change is an extra `node_modules` line.
- **`.env` ignored by `.gitignore`:** pre-existing. The live deploy takes its values from the platform environment, as today.
- **`company_stamp` settings `delete_many`:** pre-existing, and it only runs while stamping is not done; the boot check shows stamping stays done.
- **Audit archive:** moves rows to `*_archive` before deleting them (pre-existing, monthly).
- **TTL indexes** (login events, job runs, notifications, uploads, backups): pre-existing.
- **Demo nightly reseed:** guarded; preview host plus `DEMO_AUTO_REFRESH`, which must never be set live. Pre-existing.
- **Read-model derived deletes:** pre-existing.
- **CORS allowlist:** pre-existing; it covers `*.emergent.host`.
- **`frontend/scripts/dev.js`:** requires express, compression and dotenv without declaring them (resolved through hoisting). Pre-existing.
- **N+1 in `read_models.recompute_all`:** pre-existing.

**New environment variables:** none in product code since `phase-release-5`.
- The live secrets stay as for Release 5: `COMPANY_GUARD`, `MC1_*`, and `COMPANY_SIGNUP_ENABLED` unset or off.
- Sign-up turns on only with `COMPANY_SIGNUP_ENABLED=on` plus a Republish (see `owner_notes.md`).

## Also seen (pre-existing, not blocking)
- `GET /api/bookings/agreement-desk/list` logs "500 No response returned" now and then: 10 times in the whole preview log, at 15–26 ms. This is Starlette's BaseHTTPMiddleware reporting a client that went away before the answer. The same call answers 200 when repeated.
- The sampled peak memory of the suite run was 8,191 MB in both modes (the cgroup figure, page cache included).
- The preview mongod accepts only about 409 connections (see MC3-r2). The gate ran with 4 workers in total.
