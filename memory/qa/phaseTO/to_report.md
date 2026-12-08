# Phase TO report: the test-order leak behind test_phase5s_s4_nightly_heal

Builder E1, 2026-12-08. Branch `to` (from main af26941, after OA2-r5 was merged), worktree `/root/towt`. Lab copies only (the runner's private mongod + the private test backend on 8091). `test_database` and the KKT data were never touched.

## The finding (REQ-1296, REQ-1297)
**Class T** (test). The app is not at fault. There are two causes, and both live in the test file. The minimal order is `test_mc2_company.py` → `test_oa2r1_cold_gate.py` → `test_phase5s_s4_nightly_heal.py`.

**1. The exact leftover: mc2's companies plus an unscoped read of a per-company row.**
- `test_mc2_company.py` leaves 13 extra companies in the session's lab DB.
- About 25 s after the private test backend takes the scheduler lease, its start-up catch-up runs DAILY_DUES + NIGHTLY_INTEGRITY over every company. The lab copy has no run since 00:30 IST. That writes an `integrity_last_heal` row per company, including mc2's new ones.
- `cold_gate` supplies those ~25 s; neither file alone is enough.
- `test_heal_writes_nothing_when_ledger_lines_disagree` then read the row unscoped: `settings.find_one({"key": "integrity_last_heal"})`. `integrity_last_heal` is a per-company key (`core/company_scope.py`).
  - The query plan is IXSCAN on `co_key_1` (key, company_id), so it returns the row with the lowest company id.
  - Whenever one of mc2's random company ids sorts below KKT's `182de9cf…`, the test reads that company's empty row (`healed: [], unhealed: []`) and fails. The chance is about 1 − (1 − 0.094)^13 ≈ 72 %.
- **Proof** (`evidence/pick_*`): in 3 failing trio runs, find_one returned companies `09c4e3b8`, `00fdaa7a` and `0a221551`, all below KKT. Alone there are 9 rows, KKT's is the lowest, and the read is correct.

**2. A race with the private backend's own work.** The heal tests run their own nightly in a subprocess, then read the work booking's `ledger_rev` and its heal row. The private test backend may do the same work at that very moment:
- its start-up step `reconcile` rebuilds every booking when its last run is more than 24 h old;
- its scheduler catch-up runs about 25 s after it takes the lease.
- **Proof** (`evidence/tim_*`, `to_alone_*`, `to_probe*`):
  - With a pure 24 s sleep instead of mc2 + cold_gate (no state at all, `-n 0`), the tests failed 2 of 2. In every run, the backend's DAILY_DUES + NIGHTLY_INTEGRITY started at the moment the heal tests started.
  - Alone at 02:30 UTC, 2 of 2 failed with `ledger_rev` 39 → 40: the start-up reconcile rebuilt the booking under test 2.

**Ruled out:** module state. Each half of cold_gate after mc2 passes (`to_a`, `to_b`), the writer is another process, and the reader is raw pymongo. Also ruled out: the home company setting, the oldest company, the lock and stamping (OA2-r4 probes), and environment variables.

## The fix (REQ-1298): test-only, in the one test file, no check weakened
- Test 2 reads the heal row **for the booking's own company**: one line, plus one line to look up `company_id`.
- A module fixture `_backend_quiet` waits until the backend's start-up is done (`/api/health` `startup.done`) and tonight's DAILY_DUES + NIGHTLY_INTEGRITY have finished with none RUNNING. It waits at most 180 s, then fails with a clear message. On a warm suite it costs nothing; on a cold start it waits for the backend's ~25 s catch-up.
- **Size (rule 6): +33 / −1 LOC, in 1 file.**
  - Branches added: 1 loop and 1 `if` (with an early return) in the fixture, plus 1 conditional expression in `_since_0030_ist`. Nothing else.
  - New functions are fully typed: `_since_0030_ist() -> str`, `_backend_quiet() -> None`.
  - No new abstraction.
- **Order of discovery:** the first version (fixture only) still failed the trio 5 of 6 (`evidence/after_v1`). The probe then named cause 1 and the scoped read was added. The fixture was then simplified for rule 6, and every proof was rerun on the final code.

## Proof (REQ-1299, Q-294, JRN-759)
| run (lab) | before (main af26941) | after (final fix) |
|---|---|---|
| minimal order, sa ×3 | 2 of 3 fail | 3/3 pass |
| minimal order, rs ×3 | 2 of 3 fail | 3/3 pass |
| alone, sa ×3 | 3/3 pass now (2/2 failed at 02:30) | 3/3 pass |
| 24 s sleep + heal, `-n 0` | 2/2 fail (`tim_sleep_*`) | 3/3 pass |
| 24 s sleep + heal, `-n 1` | 3/3 pass | 3/3 pass |

The before column is probabilistic (cause 1 is about 72 % per run), so 2 of 3 is the expected shape.

**Full suites, 4 × 1:** **sa: 1650 passed / 1 failed. rs: 1653 passed / 0 failed.** `nightly_heal` passed in both.

**Shuffled-order full runs:** two complete one-worker runs in a random file order (seeds 1 and 2, sa and rs). **Seed 1 (sa): 1650 passed / 1 failed. Seed 2 (rs): 1652 passed / 1 failed.** The nightly_heal tests passed in both.

**Isolation and static:** the isolation proof found 0 leaks. Static + format + round3 + error registry + nightly_heal: 41/41.

## Found by these gates, not TO's (for a new pocket): `test_b2_history.py`
**The 3 failures, all in this one file:**
- `test_detail_record_story_and_around` failed in both shuffled runs. A row's own "around" list did not contain that row.
- `test_cursor_pages_ordered_no_overlap_and_count_agrees` failed once in sa shard 3: the API count was 4235 and the DB count 4236. One Booking row was written between the two reads.

**Why the TO change cannot have caused them:**
- In sa shard 3 the heal module is not in that shard at all (it is in shard 4, with its own server).
- In shuffled seed 1, b2_history is file 67 and the heal module is file 165. Everything that ran before and during b2 is byte-identical to main.
- Alone, b2_history passes 2/2 on both `to` and main. The seed-1 prefix (the first 67 files) passes on both too, so it is timing/volume dependent, not deterministic.

**Likely cause of the "around" failure: an app behaviour (class A).**
- `GET /history/{id}/around` uses `rows_where(..., 300)`, which is oldest first and capped at 300 (`services/history.py:443`).
- If the same person made more than 300 changes in the ±30 min window, the newest rows, including the clicked row itself, are cut off.
- In a long suite the shared test owner easily makes 300+ changes in an hour.
- On billpe.com this means: a person who made more than 300 changes in an hour opens "around" on a late change and does not see that change in the list.

**The count failure is the known §8 load flake** ("b2 cursor count (audit count)", seen in CM): the test reads the API count and then the DB count while background jobs may write. Rerun alone, it passes (2/2 on `to` and on main). Not fixed here (one pocket, one file).

## Same class, not fixed here (one test file per pocket)
- `tests/conftest.py:216` reads the company key `story` unscoped.
- `tests/test_phase5s_s4_stale_money.py:56` reads `catalogues_version` unscoped.
- These can only bite if an earlier test gives another company that key. They are listed in FORK_GUIDE §8.

## Root's note 2: `redate_receipt_rows` (analysis only)
- **It does not run per build or per Republish.** It is in `ONE_TIME_STEPS`, watermarked by (step, VERSION "11.0.0") in `migrations`.
  - Both lab sources hold `{step: redate_receipt_rows, version: 11.0.0, done 2026-11-18}`, so it is skipped. Skipped steps are not logged; its "rebuilt" line never appears in any boot log.
  - It would run again only when VERSION changes.
- **The step that does rebuild at boot is the daily start-up step `reconcile`** (`routers/admin.reconcile_all`). It rebuilds every booking of the home company. It runs at a start-up whenever its last start-up run is more than 24 h old, and only start-up refreshes its watermark; the nightly does not. On billpe.com, that means a Republish more than 24 h after the last one.
- **What reconcile writes** (`evidence/reconcile_probe.json`: a private copy of kkt_r5_src with 88 bookings, run twice):
  - `bookings`: `ledger_rebuilt_at` = now, and `ledger_rev` +1 for each booking (88 bumps).
  - `ledger_entries`: the 3035 rows are deleted and re-inserted. The content is identical except for new row ids.
  - Unchanged: `summary`, `money_snapshot`, `other_charges`, bills, `money_rev`. There were 0 mismatches.
  - No History or audit rows. Every other collection is unchanged.
  - Every booking's 3I change marker (`booking_marks`) moves, so report figures fingerprinted on it recompute on their next open.
  - It takes 1.3–1.4 s on 88 bookings.
- **Verdict:** not byte-identical (new row ids, `ledger_rebuilt_at`, `ledger_rev`), but idempotent, with no visible change and no History. This is recorded as known R7 behaviour for a later pocket.

## Merge (JRN-760)
`pre-merge-to` = af26941. `git merge --no-ff to` → **248d43e**, tagged `phase-to-merged`.
- No conflicts. The merge changes one test file and this report; no dependency or frontend changes.
- **Preview after the backend restart:** health shows build 248d43e with start-up done, openapi returns 200, and SERVED == FRESH.
- **DB diff pre → post:** `speed_samples` +1 only (a plain restart).
- **Own + static tests:** 41/41 in both sa and rs. The isolation proof found 0 leaks. Gate output: `evidence/merge_gate.txt`.
- **Note:** the container itself restarted at about 10:59 UTC during the gates. The preview came back on af26941 by itself, and the lab runs were resumed. I did not restart anything except the merge's own backend restart.
