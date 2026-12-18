# Phase BKA3c (MASTER_PLAN P10): booking create on the owner-app API

- Branch `bka3c` (worktree /root/bka3cwt), from `phase-bka3b`. Not merged: main stays at 8733747 (the owner's Android build).
- Tag `phase-bka3c`.

## What was built
- **`POST /api/owner-app/v1/sales/bookings`**: calls the website's own `create_booking` in-process, unchanged, inside the BKA3a writer lane.
  - Before the call: the rights check is run again (`sales.booking.create`; the direct call skips the route's own dependency), the company-lock check, 30 writes a minute per phone, and an `Idempotency-Key` (BKA3a status table: 2xx and deterministic business 4xx stored; 401/403/409/429/5xx never stored).
  - App History rows carry `after.via = "owner_app"`. Website calls are unchanged.
- **PIN stamp** (REQ-1513/1514): a successful `/unlock` writes `pin_ok_at` on that phone's link. A create takes it with one `find_one_and_update` (≤ 120 s old, then cleared). A missing or old stamp gives `401 PIN_REQUIRED` and writes nothing.
  - A same-key replay of a stored answer needs no PIN.
  - docs/owner-app/README.md §18: "**A new PIN is needed after any failed attempt that reached the server**".
- **Wizard reads**: booking settings, parking (list / attach / detach through the writer lane), sales people.
- **Price** (`POST /sales/flats/{id}/price`, REQ-1518): follows the website wizard (WP5 ruling B). The BKA1b Account-only branch is retired here. Present stays P5-free.
- **Generated files**, regenerated only by their own generators:
  - `docs/owner-app/contract.json` (`tools.owner_app_docs --write`): +6 routes, plus the price route's note (WP5 B). REPORTS.md is unchanged.
  - `security/permission_matrix.json` (the test's own rebuild): +6 keys, 0 removed, 0 changed.
  - `docs/openapi/v1.json` (`tools.openapi_snapshot --write`): +6 paths, plus the price docstring.
  - `memory/qa/phaseMC0/data_map.json`: the 6 new routes from `tools/mc0_map.py` appended, as in BKA3b. Routes 826 → 832, nothing else.

## Rollback finding (the 4th targeted test): case (a) + RB1
- **Root cause, case (a), in our test.**
  - The first version called the website handler in-process with httpx. That skips the suite's `requests` shim, which costs the flat and turns the old body into the v2 price card. So the handler answered `409 COST_NOT_SET` before any write.
  - Fixed in the test only: it builds the body with the suite's own `_v2_body`.
- **The fault point was also wrong.** The test raised *after* a real booking insert. In `create_booking`, that insert is the last write, and it registers its own undo (`uow.on_rollback`) only after it returns. A failure between the two cannot happen in the code.
  - The test now fails at the phase-bk fault point (`tools/lab/bk_fault_lab.py`): the number step raises after the flat claim, the status counts and the parking, inside the unit of work.
  - Result: no booking, no ledger rows, and the number is free (the next booking takes the very same number: no gap).
- **RB1, a website finding (case-b type), not changed in this pocket.** This is ordered-writes mode (no Mongo transactions: the standard suite and any standalone Mongo). After a failed create, the website's own compensator puts the flat back to `Available` with `booking_id` and `hold` set to null. But it **keeps the claim's `version + 1`** and **re-stamps `status_changed_at/by`**.
  - With transactions on (`KKT_EXPECT_TRANSACTIONS=1` in production), the abort leaves the flat exactly as it was.
  - The test asserts exactly what the website does, in each mode. It passes in the sa suite and in the rs (replica-set) suite.
  - Backlog: **RB1**, its own pocket. Make the create compensator restore the flat's prior version and hold (or bring back the pre-claim document).

## Results (Must / Plan)
| Q | What | Result | Must | Plan |
|---|---|---|---|---|
| Q-1468 | 40 website/app twins (lead conversion ×4, held-for-customer ×4, an extra parking slot ×1, co-applicants, broker, discounts, plans, P5 0/ ≠ 0) | 40/40 booked, **0 differences** over booking + answer + 161 ledger, 79 demand, 130 document, 25 letter, 1,981 notification, 40 lead, 365 History rows; every app History row `via: owner_app` | Pass | Pass |
| Q-1469 | 100 races (50 phone/phone, 50 phone/website) + 20 keys × 10 replays | 100/100 exactly one booking, every loser `409 FLAT_NOT_AVAILABLE`; 200 replays → 200 × 201, **1 booking per key**; website idempotency claims on app paths: 0 | Pass | Pass |
| Q-1470 | numbers across twins + races + replays + failures + in-flight lock | BK 3375–3503 (129) and DM 25683–26162 (480): unique, **0 gaps**; twins run BK 80 / DM 158, 0 gaps. In-flight lock (2 phones + 8 website, lock mid-run): 9 whole, 1 absent (`409 LOCKED`), **0 partial**; locked create: 409, 0 written | Pass | Pass |
| Q-1471 | same 15 bookings on two fresh copies (website vs app) | per-booking demand schedules (32 rows) **0 differences**; Universal (23 dumps) 0; Universal tie-out laws 41/41 on both; FIN golden (396 responses): **0 differences**, noise 0. Listed, not counted: 5 "oldest bill" ties (114 lines): the column picks one of two demands of the **same booking with the same due date** (checked on both copies; the rows themselves are equal) | Pass | Pass |
| Q-1472 | website p95, 10 phones at 60/min, 0.75 % creates (each after /unlock), website-only control at the same mix | app +10.5 / +8.0 / +4.1 / +7.8 % (median **+7.95 %**); control +10.2 / +3.2 / −1.8 / +5.2 % (median +4.2 %); app − control: +0.3 / +4.8 / +5.9 / +2.6 (median +3.7). A 4th trial was run because trial 3's control fell below base (as in BKA3b) | Pass (≤ 15 % every trial; ≤ control + 5 in the median and 3/4 trials) | Pass on the median (+7.95 ≤ 10); trial 1 alone was +10.5 |

- PIN / rights (REQ-1513/1517): no stamp → 401 `PIN_REQUIRED`; stamp > 120 s → 401; no `sales.booking.create` → the website's 403 `PERMISSION_DENIED`; 0 written.
- Lab notes: the twins and races each ran on a fresh copy of the preview (private mongod 27141, fake storage, no Supabase). Projects with no costed flat get their Flat cost set through the website (`PUT /api/flat-cost`) to have enough flats for 131 creates. Lab data dirs are removed after each run.
- An earlier twins run compared 0 demand rows: booking-time demands carry `posted_at`, not `created_at`. It was fixed (`rows_compared` is now in the evidence) and re-run; the table above is the re-run.

## Evidence (memory/qa/phaseBKA3c/evidence/)
- `twins.json`: Q-1468 + PIN/rights + twins-run gap (lab `tools/lab/bka3c_lab.py --part twins`)
- `races.json`: Q-1469 races/replays, Q-1470 gap + in-flight lock (`--part races`)
- `q1471_demands_universal.json`, `q1471_fin_golden.json` (+ `q1471_fin_golden_raw_diff.txt`, before the id→number / tie rule), `q1471_universal_tieout_laws.txt` (`tools/lab/bka3c_fin.py`, runner `bka3c_fin.sh`)
- `speed_1..4.json`: Q-1472 (`tools/lab/bka3c_speed.py`, runner `bka3c_run.sh`)
- `targeted.txt`, `rollback_rs.txt`, `full_suite.txt`

## Tests
- Targeted (18 files: bka*, oa*, r8f1, permission matrix, txn runner): 191 passed, 0 failed. The rollback file also passes on rs.
- Standard full suite (sa, 4 shards × 1 worker, wrapper method): 450 / 2 skipped; 395 / 4 skipped; 563; 420 / 8 skipped → **1,828 passed, 0 failed** (14 skipped).
  - The first shard-2 run failed 1 test: `test_mc0_scope::test_q188`, the MC0 map lacking the 6 new routes. The map was regenerated (above) and shard 2 was re-run by the wrapper (`full_rerun.sh`): 395 passed.

## Backlog
- **RB1**: the create compensator in ordered-writes mode keeps the claim's version step and re-stamps `status_changed_*` (above). Its own pocket.
- IDEM1 and WB1 are unchanged (BKA3a).
