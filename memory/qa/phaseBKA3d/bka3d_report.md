# Phase BKA3d (P11) — owner-app booking reads: report

Branch `bka3d`, worktree `/root/bka3dwt`, rebased onto `phase-lane1` (5f9e65d). Backend only. Not merged; main stays 8733747.

## 1. What shipped
- 10 read-only routes under `/api/owner-app/v1/sales/bookings…` (`routers/owner_app_booking_read.py`): list, detail,
  demands, plan-timeline, ledger, bundle, refunds, actions, cash-band, cancellation-preview. Each is a thin in-process wrapper
  around the website handler: the reader lane, then the website route's own `require()` and `ensure_project_access`, then the
  website handler, rendered by the website's default response class (one JSON encode, e373c02). No money / P5 / refusal
  policy of its own; cash-band follows the website (WP5 ruling B).
- Parts: an answer is at most 60 KB; long lists come in parts whose joined pages equal the website's whole answer.
- OA-DR: drill rows that name a booking carry `booking_id` (last field); tokens, signing, row order and every other field
  unchanged.
- Generated with the project generators: OpenAPI, permission matrix, owner-app contract/REPORTS, MC0 map (+10 routes).

## 2. The answer cache (tried, dropped)
An answer cache (a shared per-company write version bumped on every database write) was built and proven fresh (`19c1fab`,
kept as tag `bka3d-cache-wip`; after the rebase onto phase-lane1 the same commits are `2f501dd` (the cache) and `2ae228e`
(its lab evidence) in this branch's log). It still missed Q-1475's Must (15.4 / 12.2 / 19.6 %), and its version doc made every
website write a double write. Root dropped it; `b0d1b4c` restores the uncached wrappers. Its evidence:
`evidence_cache_try/`.

## 3. Results (uncached wrappers on phase-lane1)

| Check | Result |
|---|---|
| Q-1473/1474 live-like copy: every booking, every route, Owner / Accounts / Sales / one-project person | **6,182 compared, 6,182 byte-equal**, largest 59,910 B; joined pages = the website's whole answer |
| Volume copy (1,500 bookings, 300 checked) | **17,522 compared, 17,522 byte-equal**, 13,454 parts, 1,127 multi-part answers; another project's booking → 404 on both, every route |
| Lock mid-session | every route 409 while locked, 200 and equal again after unlock |
| OA-DR tie-out | 487 figures, 0 differences, 529 drill calls; old rows byte-equal apart from `booking_id` |
| Fresh after writes (12 write paths) | all 12: the next app answer equals the website's — website and owner-app customer edits, receipt, ledger rebuild, a database-layer write from another process, the hold-expiry sweep, **the daily dues engine (DAILY_DUES)**, **the overdue reminders job**, an import (parking slots), booking create, cancellation with a refund, transfer |
| Rights / scope | the ledger right taken off → 403 on both; a project out of scope → 404 on both |

### Q-1475 speed (method unchanged; Must ≤ 15 %, Plan ≤ 10 %)

| Trial | App change | Website-only control | App − control |
|---|---|---|---|
| 1 | +10.3 % (p95 80.9 → 89.2 ms) | +8.9 % | 1.4 |
| 2 | +7.4 % (80.2 → 86.1) | +5.0 % | 2.4 |
| 3 | +4.3 % (77.4 → 80.7) | +7.8 % | −3.5 |

**Must met in 3 of 3; Plan in 2 of 3** (trial 1 +10.3 %). Every call 200 (1,590 app, 1,280 website), 10 devices, no reconnects.
Control spread: this run +5.0 to +8.9 % (3.9 points). Earlier today, the same method: +11.5 to +13.1 % (cache try) and
+0.5 to +6.7 % (first uncached runs). The box's own noise is as large as the app's share.

## 4. Interest and reminder jobs
- **Interest: no such job exists in the code.** `evidence/jobs_grep.txt`: the leader's scheduled loops are listed; every
  "interest" hit is a lead label / lead source, the reminder letter's policy text, or the builder's own project-loan
  schedule (computed when read). Nothing posts customer interest.
- **Reminders: a job does exist** — `_reminders_loop` → `services/messaging/reminders.run_overdue_reminders` (and the daily
  dues engine `run_dues_for_all`). My earlier note that I "couldn't find" them was wrong for reminders. Both are now in the
  freshness lab (above), run from another process; the next app answers equal the website's.

## 5. Backlog
- **IMP1** (website, high in the R12 fix list): flat-pricing import confirm → 500 `KeyError: 'price'` (preview saves
  `price_paise`, confirm reads `price`). Not fixed.
- **LANE1** done as its own pocket (`phase-lane1`).

## 6. Full suite, tag, bundle
Full suite (4 shards, sa): **1,862 passed, 14 skipped, 0 failed** — 531 + 476 + 437 + 417, plus
`test_a3_status.py::test_race_status_changes_and_bookings_on_the_same_flats` (a website flat-status race test; BKA3d adds
read routes only), which failed once in a 15-minute shard and passed on its rerun (7 / 7). `evidence/full_suite.txt`.
Tag `phase-bka3d` (not merged). Bundle and off-box restore-check: see the root message.
