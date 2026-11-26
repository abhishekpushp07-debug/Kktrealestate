# 5S S2: one-call screens (pocket 1)

Base: main `45d199c` (phase-3o). Commits: `9809767`, `5ec8219`. Tuned to live: 1 worker, reload off.

## What changed
- **Booking page: 5 calls → 1.**
  - Before, it made 5 calls: `/bookings/{id}`, `/ledger`, `/actions`, `/plan-timeline` and `/agreement`.
  - Now it makes one call to `GET /api/bookings/{id}/bundle`. This runs the five existing handlers concurrently and
    returns exactly what each one returns (test: bundle == each call).
  - It needs the same permissions as before: `sales.booking.view` plus `finance.ledger.view`. The agreement part is
    included only for users the agreement endpoint allows; otherwise it is null and the card is hidden, as before.
- **Home: 4 screen calls → 2.**
  - The bundle now also carries the loan reminders and pinned views (`extras`), each computed by the same function as
    its own endpoint and gated by that endpoint's permissions.
  - The agreement strip stays a parallel call, but `?counts_only=true` sends only the counts, not the 1,500 desk rows.
    Its compute is the whole desk; putting it inside the bundle held the bundle back.
  - The shell calls (bootstrap, catalogues, settings, notifications) are unchanged.
- **Compact booking list rows:** `GET /api/bookings?view=compact` returns only the tile fields. The plan bar segments
  are `[seq, name, percent, status]`. The default shape is unchanged, so every other caller is unaffected.
- **Size:** 24 tiles went from 204.5 KB to 22.1 KB raw, and from 25.7 KB to 2.6 KB gzip. That is ≤ 60 KB per 50 rows
  (REQ-668). The test checks the rows are a subset of the full rows.

## Before/after on one server and one dataset (`tests/test_phase5s_s2_lab.py`, test DB, sequential calls)
| Screen | calls | KB raw | KB gzip | first ms | warm median ms |
|---|---|---|---|---|---|
| Booking page | 5 → 1 | 114.5 → 114.6 | 15.0 → 14.0 | 47 → 29 | 47 → 31 |
| Home (screen calls) | 4 → 2 | 89.3 → 44.7 | 17.7 → 11.2 | 35 → 71 (FY, cold) | 35 → 19 |
| Bookings list (24 tiles) | 1 → 1 | 204.5 → 22.1 | 25.7 → 2.6 | 38 → 25 | 34 → 24 |

## Load lab, 1 worker (as live), kkt_volume copy, 1 / 10 / 25 users × 90 s (`lab_before.md` / `lab_after.md`)
Screens: p50 / p95 ms. Samples are 25–65 per screen per step, so p95 is close to the slowest 2–3 samples.

| Users | Home | Bookings list | Booking page | Customer | Dues | CPU avg % | 503 shed |
|---|---|---|---|---|---|---|---|
| 1 before → after | 198 → (no sample) | 50 → 66 | 34 / 36 → 23 / 23 | 29 / 31 → 29 / 29 | 191 / 303 → 36 / 304 | 15 → 16 | 0 → 0 |
| 10 before → after | 277 / 423 → 173 / 825 | 86 / 597 → 63 / 470 | 42 / 220 → 28 / 110 | 44 / 308 → 50 / 192 | 240 / 495 → 194 / 715 | 56 → 55 | 0 → 1 |
| 25 before → after | 1255 / 3115 → 1302 / 5122 | 732 / 1873 → 457 / 1472 | 315 / 1225 → 218 / 1167 | 1101 / 2603 → 575 / 2288 | 777 / 1764 → 573 / 1932 | 106 → 102 | 98 → 56 |

How to read it:
- **Better:** fewer calls and far less data per screen. The booking page and booking list are faster at the median and
  at p95, and fewer requests were shed at 25 users.
- **Not better:** at 10 and 25 users, Home's p95 is worse.
  - Even trivial endpoints got slower at p95 in the same step: notifications 129 → 185 ms server time, views 112 → 186.
  - That is head-of-line blocking on the single event loop: one request's CPU makes everything behind it wait. S2 does
    not change that.
- **At 25 users the one worker is CPU-saturated** (~100 %) in both runs. Pocket 3 (CPU off the loop) is the one that
  targets the tail.
- Ledger tie-out inside both lab DBs: 0 failed. The test DB was untouched.

## Gates (`/root/kkt_qa_archive/gates_5s_s2`, base 45d199c)
- SERVED == FRESH (HEAD e191567, main.0db44883.js). Q-96 IDENTICAL on both suites. Tie-out 0 failed; CI build clean.
- Harness: **0 differences**. The only addition is `/api/home/bundle .body.extras`, plus 8 order-only lists (tied sort keys).
- Standalone: 1326 passed, 14 skipped, 3 failed.
  - The known baseline `test_f5_project_statement_needs_project`.
  - Two that this pocket caused, both fixed in e191567 and passing there:
    - The OpenAPI snapshot was stale (new routes and params); regenerated.
    - My Home-extras test compared without the rupee twins that the Home bundle adds to every `*_paise` key.
- Replica-set (at e191567): 1329 passed, 13 skipped, 1 failed (the known baseline).
  - Peak memory 8,192 MB, at the 8 GB container limit, but `oom_kill 0`.
- Browser check (admin, preview):
  - **Home:** the screen's own calls are `/home/bundle` and the agreement counts, plus the shell's bootstrap,
    catalogues, settings and notifications. The agreement strip and pinned views render.
  - **Bookings list:** one `view=compact` call; tiles show the plan bar, stage, due and the three totals.
  - **Booking page:** one `/bookings/{id}/bundle` call. The hero, the agreement card and the payment-plan stepper all
    render.

## Home A/B (root's request after S2) — `ab_pooled.md`, raw samples pooled over 2 runs per arm
Lab: 1 worker, kkt_volume copy, 10 then 25 users × 300 s per step, 6 runs in one session.
Arms:
- **pre**: phase-3o code and the old Home calls (bundle + full desk + loans + presets).
- **off**: S2 code with `KKT_HOME_EXTRAS=off` (bundle + counts-only desk + loans + presets, each its own call).
- **on**: S2 default (bundle with loans + pins inside, run beside the widgets, plus counts-only desk).

Fix before the A/B (2d995fa): the extras used to run *after* the widget gather; they now run beside it.

| Users | Home arm | n | p50 | p95 | p99 | shed 503 (whole step, both runs) |
|---|---|---|---|---|---|---|
| 10 | pre | 226 | 283 | 1101 | 2281 | 0 |
| 10 | off | 243 | 172 | 641 | 1294 | 0 |
| 10 | on | 236 | 184 | 639 | 1308 | 0 |
| 25 | pre | 372 | 1526 | 5487 | 7242 | 263 |
| 25 | off | 367 | 1190 | 4426 | 5991 | 198 |
| 25 | on | 374 | 1244 | 4630 | 5725 | 125 |

Per-run Home p95 at 25 users, to show the spread:
- pre: 4018 / 5838
- off: 4836 / 3613
- on: 4630 / 4282

Booking page at 25 users, p95 / p99:
- pre: 1567 / 2338
- on: 1436 / 1823

**Decision: keep "on".**
- Home is better than pre at p50, p95 and p99 in both steps. At 10 users p95 is 1101 → 639 ms; at 25 users it is
  5487 → 4630 ms.
- On and off are within run-to-run spread of each other: equal at 10 users, 4630 vs 4426 ms at 25, where off's own two
  runs differ by 1.2 s.
- On sends 2 fewer requests per Home open and sheds the fewest requests at 25 users.
- The earlier 90 s comparison that made Home look worse (825 / 5122) had about 30 samples per step, and it ran the
  extras serially after the widgets. Both are fixed here.

## Full standalone suite at the S2 Home HEAD (2d995fa, `/root/kkt_qa_archive/gates_5s_s2b`)
- 1327 passed, 14 skipped, 2 failed.
  - The known baseline `test_f5_project_statement_needs_project`.
  - `test_backend_ruff_format_clean`: the new lab helper `tools/lab/ab_pool.py` was unformatted. It is now formatted,
    and `ruff format --check` is clean.
- Q-96 IDENTICAL; tie-out 0 failed. Peak memory 8,191 MB (oom_kill 0).
- Harness: 0 differences. The only addition is `extras`, plus 7 order-only lists.
- **The served-build guard worked.** The gate printed `SERVED STALE`, because the frontend had not been restarted after
  the Home change. I restarted it, which rebuilt the bundle, and the re-check printed `SERVED == FRESH`
  (HEAD 2d995fa, main.787e9d75.js).
