# 5S S4 pocket 3: CPU off the event loop + nightly heal. Lab, decision, and the two-worker evidence

## What is merged (main `b92820f`, branch `s5/s4-heal`)
- Nightly heal (`services/integrity_heal.py`) + System Health amber/red notice + test `test_phase5s_s4_nightly_heal.py`.
- `_flush` lease step extracted into `_lease_scopes`. This fixes the C901 gate (16 > 15) seen in the triage gates.
- Lab harness:
  - a booking-PDF action (statement / cost sheet / allotment) in the report mix;
  - a quiesce step before the tie-out copy: wait until `read_model_marks` has been empty for 3 s.

## What is NOT merged: the thread offload (`asyncio.to_thread` around PDF / Universal / report builds, branch `s5/s4-p3` `1f4319e`)
Lab: 1 worker, 10 and 25 users × 300 s, 3 before + 3 after alternating, raw samples pooled (`ab_pooled.md`). p95 in ms:

| 25 users | before | after (offload) |
|---|---|---|
| Home | 6406 (6636 / 5637 / 9456) | 7203 (7930 / 7186 / 6992) |
| Booking page | 1902 | 1972 |
| Bookings list | 2621 | 2792 |
| Customer | 3865 | 4070 |
| Reports hub | 9380 | 10605 |
| Universal | 6126 | 6641 |
| Book PDF | 9897 | 12359 |
| Booking PDF | 2162 | 2702 |
| 503s shed per run | 123 / 101 / 134 | 67 / 87 / 31 |
| req/s | 11.5 / 11.9 / 11.1 | 10.9 / 11.5 / 11.7 |

- With the offload, about half as many requests are shed. The loop-lag probe sees less lag, so fewer requests are refused, but p95 gets worse almost everywhere at 25 users.
- Cause: the GIL. A build in a thread still competes with the event loop for the one interpreter. It adds no CPU capacity, it only spreads the same CPU across more concurrent requests.
- Under the "worse p95 is a regression" rule it stays out. At 10 users the results are mixed and inside the run spread.
- A process pool would add capacity, but every build would have to pickle its dataset. That is not worth it while a second worker gives the same result with no code change.

## Two workers (operational, not code): lab evidence, current code
Same lab, `--workers 2`, 2 runs (`w2_pooled.md`). p95 in ms:

| 25 users | 1 worker (before, 3 runs) | 2 workers (2 runs) |
|---|---|---|
| Home | 6406 | **4396** (4692 / 4007) |
| Booking page | 1902 | **1226** |
| Bookings list | 2621 | **1673** |
| Customer | 3865 | **2348** |
| Dues | 2792 | **2182** |
| Reports hub | 9380 | 9029 |
| Universal | 6126 | 5747 |
| Book PDF | 9897 | 8828 |
| 503s shed per run | 119 avg | **8 / 4** |
| req/s | 11.5 | **14.2 / 14.9** |
| CPU avg | 95–97 % (one core) | 134–136 % |
| RSS max | ~500 MB | ~1.1–1.2 GB (both workers) |

- At 10 users every screen is also faster (Home 792 → 528, Customer 497 → 231, Reports hub 2610 → 1514).
- **Recommendation: two workers on live.** The app already runs as several copies safely:
  - the booking lease for money;
  - the scheduler leader lease;
  - shared read-model marks, plus the new per-scope flush lease;
  - stamps in Mongo.
- **Operational action (not a code change):**
  - The deployment's worker count has to be set to 2: uvicorn `--workers 2`, or 2 replicas.
  - The live plan needs at least 2 vCPU and about 1.2 GB of memory for the app.
  - Code alone cannot change this, so the owner or the platform has to do it.
- Home p95 at 25 users, which was left OPEN after pocket 2: it is load-bound, not code-bound. The 2-worker runs bring it down to 4.0–4.7 s.

## Tie-out under load
- One 1-worker **before** run (`ab_before_2`) failed "trends current month split" by ₹97,500. That happened on main, which already has the pocket 2 flush lock and the triage lease.
- Cause: the lab copied the DB for the tie-out while the server's last debounced flush was still landing. mongodump is not a point-in-time snapshot across collections, so the copy can hold new payments, the old buckets and an already-cleared mark.
- The harness now waits until every mark has cleared ("read models settled before the tie-out copy: True"). Both 2-worker runs since then: tie-out 0 failed.

## Gates (main `37c7ec6`, then `26b2262` for the format fix)
- Golden 302 responses, 0 differences. Tie-out EXIT 0. Old-model EXIT 0. CI build clean. Served == fresh (`main.23169db7.js`).
- Q-96 IDENTICAL, both standalone and replica set.
- Standalone suite: 1331 passed, 2 failed.
  - Known baseline `test_f5_project_statement_needs_project`.
  - `test_format_gate::test_no_source_line_over_160_chars`: two lines in the new heal test. Fixed in `26b2262`; the format gate then passed alone (6 passed).
- Replica-set suite (it ran on `26b2262`): 1334 passed, 13 skipped, **1 failed = the known baseline only**. Not a clean pass. Peak memory 8191 MB.
- UI check on preview: Settings → Integrity "Clean · 85 bookings checked · 0 findings". No heal notice, because nothing was healed.
