# 5S S4 pocket 2: per-domain data stamps + money safety

Base: main `a625607` (phase-5s-s2-home). Commits: `00e60ea`, `19c28f6`, `fba5cab`. Tuned to live: 1 worker, reload
off, multi-document transactions, 3+ copies.

## What changed
1. **Masters are keyed by their own version** (`catalogue_stamp` = data epoch + catalogue version).
   - Before, they were keyed by the shared data stamp, so every receipt or bill threw the dropdown bundle away.
   - The version moves on any master write; the epoch moves on restore or reseed.
   - Inventory reports and the static Home parts were already per-domain (3I). The probe below proves it.
2. **Stamp probe** (`tools/stamp_probe.py` + `test_phase5s_s4_stamps.py`): it runs in its own interpreter and checks
   which stamps each money action moves.
   - `payment.create`, `waiver.approve`, `refund.create` and `ledger.rebuild` move **only** the money stamps: the money
     report stamp and the shared stamp. Masters, inventory and static Home stay put.
   - `demand.raise` also moves Home's static part, because it shows the next milestone.
3. **Stale-money test** (`test_phase5s_s4_stale_money.py`): it reads with no wait right after a receipt.
   - The booking, the booking bundle, the ledger, the compact tile's due and Home's cash-today all show the receipt at
     once.
   - The Masters bundle answers 304 with the same ETag.
4. **Read-model race fixed (found by this pocket's lab, on main):**
   - **The race:** the debounced read-model flush and the 60 s sweep could run at the same time in one process. An
     older trends compute could then write last, leaving the month's bucket one receipt short.
     - The `before` lab tie-out failed on exactly this: trends current month ₹41,41,000 vs raw ₹41,41,500.
   - **Fix:** flushes are now serialized with a lock.
   - **Also fixed:** a failed trends refresh used to clear its marks and leave stale buckets with nothing pending. It now
     re-marks its scopes, so readers serve trends from source and the sweep retries.
   - **Remaining (multi-copy):** two *copies* can still interleave trends writes, because the lock is in-process only.
     The marks and the 60 s sweep heal that within a minute. This needs root's call for the 3+ copy deployment.
5. **Lab:**
   - Payment writes that get a 503 are retried with the **same** Idempotency-Key, as the app does.
   - After every run the lab asserts there are 0 duplicate receipt idempotency keys, receipt numbers, bill numbers, and
     bills per booking + stage.

## Drills (`tools.db_audit_drills`, scratch copy of kkt_volume, 2 servers sharing one DB, 20 reps each)
| Drill | before (main) | after |
|---|---|---|
| Stale window, 11 money surfaces × receipt / bill / waiver | 0 s everywhere except legacy Home `>40` on one rep | 0 s everywhere except Home `>40` on one rep |
| R1 same receipt + same key at once | 1 receipt, 20/20 | 1 receipt, 20/20 |
| R2–R10 (bills, numbers, credit notes, ledgers) | identical outcome | identical outcome |

- **Home `>40`:** the after row's diff is `.business_hour: B=10 A=9`. The two servers straddled the 10:00 hour
  boundary; the field is the clock hour shown on Home, not money. The before row was a different surface on the same
  clock artefact.
- **`integrity_bad`** (summary paid ≠ Σ cleared, ₹29–35 per booking) appears identically before and after. A direct
  check of the untouched archive finds 0 such bookings, so it comes from the drill's own writes on main. I'm listing it
  for root; it is not caused by this pocket.
- Drill fix: CASH drills now pick bookings with room in the P5 bucket. The old pick hit the 3A "P5 mode" refusal.

## Load lab: 1 worker, 25 users × 300 s, 3 before + 3 after runs, raw samples pooled (`ab_pooled.md`)
| Screen | arm | n | p50 | p95 | p99 | per-run p95 |
|---|---|---|---|---|---|---|
| Home | before | 591 | 1322 | 4234 | 5247 | 3758 / 4280 / 4418 |
| Home | after | 558 | 1406 | 5058 | 6557 | 6450 / 4358 / 4628 |
| Bookings list | before | 527 | 636 | 2213 | 2849 | 2369 / 2119 / 2163 |
| Bookings list | after | 557 | 587 | 2096 | 2635 | 2170 / 2030 / 1976 |
| Booking page | before | 546 | 376 | 1400 | 2057 | 1420 / 1442 / 1392 |
| Booking page | after | 553 | 381 | 1480 | 2077 | 1460 / 1554 / 1477 |
| Customer | before | 619 | 858 | 2897 | 3586 | 3168 / 2571 / 3060 |
| Customer | after | 588 | 987 | 2658 | 3628 | 2541 / 2796 / 2672 |
| Dues | before | 611 | 784 | 2133 | 2806 | 2252 / 2152 / 2018 |
| Dues | after | 597 | 710 | 1857 | 2520 | 1945 / 1999 / 1606 |

- **Home's pooled p95 is worse (4234 → 5058), and that comes from one run (6450).** The other two after-runs (4358,
  4628) sit inside before's range plus about 200 ms.
  - Nothing in this pocket's diff is on Home's request path: catalogues, the probe, the tests, the read-model flush lock
    and the lab.
  - The 25-user step is CPU-saturated (105–109 %) in every run.
  - Per root's rule this stays **open until proven**. I can run 2 more pairs if root wants it settled before the tag.
- Bookings list, Customer and Dues are better at p95; the Booking page is +80 ms (within its spread).
- Requests shed per run: before 120 / 151 / 78, after 107 / 74 / 98.
- Every lab DB after the writes: **0 duplicates** of every kind.
- Tie-out: one `before` run failed on the trends race above; every after run had 0 failed.
- The lab's screen mix does not open the Masters bundle (the shell loads it once per session). The Masters gain is
  therefore proven by the probe and by the 304 in the stale-money test, not by lab timing.

## Gates (main `fba5cab` + `c246a0f`)
- Golden: 302 responses, 0 differences. Tie-out: 0 failed. Old-model copy: EXIT 0. CI build clean.
- Served build: `HEAD fba5cab · served main.787e9d75.js · fresh main.787e9d75.js · SERVED == FRESH`.
- Full suite standalone: 1329 passed, 15 skipped, **1 failed = the known baseline** `test_phase3f_engine::test_f5_project_statement_needs_project`. Not a clean pass. Peak cgroup memory 8192 MB, oom_kill 0.
- Q-96 standalone showed **DIFFERENT (bookings only)**. Demands, receipts, ledgers and plans were identical.
  - Cause: the merge hot-reloaded preview right after `q96_before` was taken. A new build runs the start-up reconcile, which rebuilds every booking (all 88 have `ledger_rebuilt_at 05:38:21`) and bumps `ledger_rev`. `--stable` skipped `ledger_rebuilt_at` but not `ledger_rev`.
  - Proof: I ran `reconcile_all()` directly. It found 0 summary mismatches. The old checksum then said `CHANGED: ['bookings']` and the new one said `IDENTICAL`.
  - Fix: `c246a0f` adds `ledger_rev` to the stable skip list.
- Replica-set suite: the pod restarted mid-run at about 06:26 UTC and wiped `/tmp`, so I re-ran it. Results are below.
- Replica-set suite rerun (KKT_TXN_STRICT=1): 1331 passed, 12 skipped, 2 failed. Peak memory 7838 MB. Q-96 rs **IDENTICAL**.
  - Known baseline failure: `test_phase3f_engine::test_f5_project_statement_needs_project`.
  - `test_fuzz_walker::test_write_routes_never_500` got a 507 `DISK_LOW` on `POST /api/universal/books`. This is an environment problem, not a code bug.
    - The replica data dir sat on `/app` (9.8 GB disk). Together with 1.4 GB of failed-run backend logs, it pushed free space under the 1.5 GB book-build guard.
    - Fix: `run_gates_3v_rs.sh` now puts the replica data on the big overlay disk (`/tmp/rs_gate_tmp`). Old test logs were gzipped losslessly (1.4 GB → 445 MB). `/app` now has 3.4 GB free.
    - Rerun of the fuzz walker on the replica set: **2 passed**, Q-96 IDENTICAL.
