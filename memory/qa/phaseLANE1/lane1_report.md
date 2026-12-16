# Phase LANE1 — a lighter owner-app lane: report

Branch `lane1` from `phase-bka3c` (93befb7), worktree `/root/lane1wt`, backend only. Not merged; main stays 8733747.
Requirement: `memory/product/phaseLANE1/requirement.md` (REQ-1530…1534, Q-1490…1493).

## 1. What changed (owner-app lane only)

| Piece | Before (phase-bka3c) | After (LANE1) |
|---|---|---|
| Checked key (the r1 `_AUTH` reuse, unchanged rules) | data stamp: 3 reads one after another; then the fresh person/company check: 2 reads; then the reader's rate-limit count | `_fresh()`: the same five reads in **one** round trip (`$unionWith`), side by side with the count |
| Reader rate-limit count | `enforce_rate_limit` → `find_one_and_update` with the database's default write concern (majority, journaled) | `_count()`: the same doc (`ownerapp-reports:{link}`, same slot, same `$inc`, same TTL), **acknowledged by the primary (w:1)** |
| Full key check (after any audited write) | unchanged | unchanged (`_check`), its count reused when it is the same link |
| `services/ttlcache.py` | `_data_stamp_read` built the value inline | the same reads, the formula moved to `stamp_value()`; `prime_stamp()` makes the lane's stamp this request's `data_stamp()` (one stamp per GET request, as before) |

- `$unionWith` keeps the company guard: the base collection goes through the scoped wrapper, and every joined collection's
  `$match` is `cs.scope_filter(coll, "find", q)` — the guard's own filter for the read it replaces. No guard code changed.
- `reader` now takes the request (the lane does device + count); `device()` is the same function for every other route.
- Refusal order unchanged: lock 409 → device/link refusals → 429 → the route's own 403/404.
- An experiment that did **not** help: sending the three stamp reads together (`asyncio.gather`) was slower than one after
  another (Motor runs each read on a thread; 3 together ≈ 1.7 ms vs ≈ 1.0 ms in a row). Dropped; `data_stamp` reads in a row again.

### Not-allowed rules
- No in-process caching of lock, rights, link or session epoch: every call still reads the data stamp and the person/company
  fresh; the lock check is the same `cs.LOCKED` check as before. The r1 key reuse is the existing rule, untouched.
- No w:0: the count is acknowledged (w:1). One honest edge: on a replica set, an increment the old primary acknowledged but had
  not yet replicated can be lost if it fails over inside that minute — that minute's count could restart a few lower once.
  Normal running: identical counts (Q-1493).
- No per-worker limit: one shared doc across workers (Q-1493: 2 workers, exactly 120 allowed).

## 2. Results

### Q-1490 Speed.Lane — device() + reader, median ms, in-process, 300 calls (Must ≤ 2.5, Plan ≤ 1.5)
Meter: `lane1_lab.py lane` (the BKA3d LANE1 meter: turn + device + reader count), before and after alternating, same copy,
the reader's doc emptied every 100 calls outside the timer.

| Run | Before (phase-bka3c) | After (LANE1) |
|---|---|---|
| 1 | 5.382 (p95 7.068) | 1.929 (p95 2.400) |
| 2 | 5.574 (p95 7.752) | 2.137 (p95 2.812) |
| 3 | 6.521 (p95 9.134) | 1.577 (p95 2.272) |

**Must met (1.58–2.14 ms, median 1.93). Plan (1.5) missed.** Before ran slower today than in the BKA3d measure (3.5–4.1):
the box is noisy (the first LANE1 try's before runs: 4.07 / 3.53 / 3.64). The same lab checked on the copy's real data that
`_fresh()` returns exactly `(data_stamp(), _still_on())` for an active person, a person switched off, and no person: all true.

### Q-1491 Trust.Unchanged — before vs after (Must 0)
`lane1_lab.py replay`: two backends on one copy (before :8092, after :8093), every owner-app route per caller — Owner,
Accounts, Sales, Partner (one project), a locked company (Owner and Sales), an unlinked phone; each report's first drill
(each backend with its own token), HISTORY's next page; write routes' refusals (422/428).
**266 compared, 266 equal, 0 differences** (status, body without request_id, headers; ETag checked to be the body's sha1 on
both). Left out only: request_id, the clock (server_time, generated_at, age_s, ms), drill tokens' build time, and History rows
the lab's own calls wrote. One unlinked-phone call differed on its first try only (the first refusal is the full one, the next
is the pre-built 401 — per backend), equal on the repeat. Plus the owner-app suites in the full suite (§3).

### Q-1492 Safety.Lock — calls served after a lock / unlink / rights change commits (Must 0)
`lane1_lab.py flips`: 10 phones (Sales 3, Accounts 3, Partner 2, Owner 2), 200 flips (100 lock, 60 rights, 40 unlink).
**907 calls judged after a commit, 0 served** (lock 758 × 409, rights 119 × 403, unlink 30 × 401).

### Q-1493 Safety.RateLimit — calls allowed beyond the limit, all workers (Must 0)
`lane1_lab.py burst`: one phone, 360 calls (3 × 120) over two after-backends inside one window, 5 runs:
**allowed 120 / 120 / 120 / 120 / 120, beyond 0**; every refusal 429 SLOW_DOWN "Too many report calls" with Retry-After.

## 3. Tests
- Targeted (owner-app, BKA, EL suites + `test_lane1_lane.py`): 36 + 38 + 71 + 48 = **193 passed**.
- `test_oa2r1_cold_gate.py`: its fake database learnt the lane's one round trip (`_fresh` from its own fake stamp and fake
  users/companies). No assertion changed.
- Full suite: §5.

## 4. Backlog
- **IMP1** (website, high in the R12 fix list): flat-pricing import confirm → 500 `KeyError: 'price'` (preview saves
  `price_paise`, confirm reads `price`). Not fixed here.
- The Q-1490 Plan (1.5 ms) is not met; the floor now is one aggregate + one count.

## 5. Full suite, tag, bundle
Full suite (4 shards × 1 worker, sa): **1,837 passed, 14 skipped, 0 failed** —
449 + 472 + 411 + 504, plus `test_connection_matrix_all_green` which failed once in shard 2 and passed on its rerun on this
tree. It is data-dependent and also failed today on untouched phase-bka3c (a different website route's 422), so it is not
LANE1. `evidence/full_suite.txt`. (Shard 1 first failed on this lab file's format and the lab-DB guard; fixed in the lab tool.)
Tag `phase-lane1` (not merged). Bundle and off-box restore-check: see the root message.
