# Phase HA — History "around" always includes the clicked change (REQ-1313…1316, Q-299, JRN-771…773)

Branch `ha` from main `3d03614` (HA docs commit). Lab only: private mongod and scratch copies. No preview data touched, no preview logins.

## The change

`backend/routers/history.py` `around`:
- It still runs today's single query first, with limit **301** instead of 300.
- If that returns ≤ 300 rows, the answer is unchanged: same rows, same order (`created_at`, `id`), same shape, byte-identical.
- If it returns > 300 rows, two more queries run:
  - the nearest ≤ 151 rows up to the clicked change (desc);
  - the nearest ≤ 151 rows from the clicked change on (asc).
- Those two results are joined by `id` and sorted the same way as today. The window is then **≤ 150 before + the clicked change + ≤ 150 after**, and the clicked change is always included.
- No `cut` flag (Q-299, simplicity first). The screen and the response shape do not change.
- No new helper and no service change (`H.rows_where` is reused).

**LOC and branches:**

| File | LOC | Branches |
|---|---|---|
| `routers/history.py` | +6 / −1 | +1 (one `if`) |
| `tests/test_ha_around.py` (new) | +52 | |
| `tests/test_index_audit.py` (before/after query entry) | +6 | |
| `tools/lab/ha_around_ab.py` (lab A/B tool) | +144 | |

**Deviation (accepted by root):** the > 300 path runs **3 queries**: the 301-row probe, then before and after. The brief said "at most 2". Keeping the probe means the common ≤ 300 path stays at one query and byte-identical.

## JRN-771: tests first

`tests/test_ha_around.py` covers two cases:
- **Busy person.** 400 rows within ±30 min; the user clicks #350.
  - **main FAILS**: the clicked change is missing, because main returns the oldest 300 (`evidence/jrn771_main.txt`: 1 failed, 1 passed).
  - **ha PASSES**: together with b2 history and the index audit, 61 passed (`evidence/jrn771_ha.txt`).
- **≤ 300 rows.** The window is the full set, in order. This passes on both.

## JRN-772: byte identity ≤ 300, and speed

`tools/lab/ha_around_ab.py` runs main and ha as two servers on **one** scratch copy of `kkt_volume`, with interleaved calls.

Sample per run:
- 300 seeded quiet days on the scratch copy only: real rows cloned into 2019, k = 1…300 rows per day, always including 300, 299, 150 and 1;
- plus every real quiet person-hour (13–14);
- plus 100 real windows over 300 rows.

The run was repeated 3 times with the first tool version, then once more (`ab_final`) with the corrected labels and the over-301 check.

| run | ≤300 byte-identical | ≤300 p50 main → ha (ms) | ≤300 p95 main → ha (ms) | >300 p50 main → ha (ms) | >300 p95 main → ha (ms) | >300 clicked present | >300 rows > 301 |
|---|---|---|---|---|---|---|---|
| ab_1 | 313/313 | 20.60 → 20.39 | 33.28 → 33.51 (+0.7%) | 37.99 → 43.58 | 51.85 → 73.82 (+42.4%) | 100/100 | – |
| ab_2 | 313/313 | 19.18 → 19.04 | 33.57 → 33.38 (−0.6%) | 34.93 → 43.14 | 41.80 → 63.22 (+51.2%) | 100/100 | – |
| ab_3 | 313/313 | 19.29 → 19.44 | 30.79 → 32.45 (+5.4%) | 35.17 → 42.25 | 41.98 → 59.45 (+41.6%) | 100/100 | – |
| ab_final | 314/314 | 18.23 → 18.79 | 32.91 → 34.23 (+4.0%) | 36.13 → 41.75 | 41.31 → 59.56 (+44.2%) | 100/100 | 0 |

**≤ 300 path:**
- 1253/1253 answers were byte-identical.
- p95 changed by +0.7 / −0.6 / +5.4 / +4.0%: a mean of **+2.4%**, within the 3% bar.
- The code path is the same single query, limit 301 instead of 300. The per-run spread is single-worker noise at about 33 ms.

**> 300 path:**
- The clicked change was present in every window (400/400), each window held 301 rows, and none held more than 301.
- p95 is about +42…51%, an extra ~15–20 ms in absolute terms. This comes from the 3 queries: the accepted deviation on the path being fixed. On that path main returned the wrong rows.

## JRN-773: gates

- **Index audit:** the new before/after query is covered by an index (`test_index_audit` entry), and the suite is green.
- **Full suites, 4×1 sa + rs** (`evidence/suites.txt`): sa 1653 passed, 1 failed; rs 1655 passed, 1 failed.
  - Both failures are `test_hub_tiles_tie`, which **fails the same way on main**: `tools/golden.py` does `from _env import …`, which works only when an earlier test has already put `tools/` on `sys.path`. `python -c "import tools.golden"` fails identically on `/app` main.
  - `test_ha_around.py` shifted the shard split, which exposed the problem. HA code does not affect it.
  - Root ruled: fix it in the separate pocket **TO2**, not inside HA.
- **One shuffled run** (seed 3, all files in one shard): **1654 passed, 14 skipped, 0 failed**.
- **Isolation:** PASS, with 0 leaks and 0 cross-company effects; 1960/1960 id-write attacks were refused (`evidence/iso_proof.md`).
- **Boot (live-like, R7 → ha):** EXIT 0. It equals the accepted OA2-r5 boot in every field except `boot_s` and the stamp-backup byte size (source copy). HA adds **no** boot writes and no History writes per boot.
- **Static:** static / format / round3 / error registry / index audit / ha_around / b2 history: 100 passed. Ruff on the changed files shows no new findings.

## Incidents

- **Disk.** The `/app` disk fell to 686 MB free, which is below the 1.5 GB `DISK_LOW` bar, so 11 book tests failed in the first sa shard_1.
  - I stopped the run and removed clean worktrees: my `ha_mainwt` and `ha_r7wt`, plus the merged `towt` and `oa2r5wt` (their branches are kept).
  - Free space went from 686 to 2182 MB, and the full suites were re-run from scratch.
  - Root rule from now on: keep ≥ 1.5 GB free at all times, and remove each worktree as soon as its branch is merged.

## Merge (MG method)
`pre-merge-ha` = 3d03614. `git merge --no-ff ha` → **d8504bd**, tagged `phase-ha-merged`.
- No conflicts and no dependency changes; 0 frontend files changed. Runtime change: `routers/history.py` only.
- **Preview after the backend restart:** health shows build d8504bd with start-up done, openapi returns 200, and SERVED == FRESH.
- **DB diff pre → post:**
  - `notifications` +809 (demand.overdue 800, visit.nudge 9) and `job_runs` +18 come from the nightly **DAILY_DUES** run at 00:30 IST (19:00 UTC; it ran at that time on Dec 5–8 too). Its sends landed at 19:04, inside the snapshot window. The merge touches no messaging code.
  - Also: `idempotency_claims` −3 (TTL expiry) and `speed_samples` +2 (boots).
  - Lesson: also keep merges out of 18:55–19:10 UTC.
- **Own + static tests:** 98/98 in both sa and rs. Isolation: PASS, 0 leaks, 0 5xx. Gate output: `evidence/merge_gate.txt`.
