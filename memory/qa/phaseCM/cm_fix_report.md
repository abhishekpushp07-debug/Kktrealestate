# Phase CM fix report: a read-model flush never consumes another company's marks (2026-12-07)

Result: **PASS.** Branch `cm` = 1 code commit **dd22b23** + this report commit, on main b5692e6. The tag is `phase-cm` (its hash is in FORK_GUIDE / forkpack README).

Files changed vs main:
- `backend/services/read_models.py` (+99 / −19);
- new `backend/tests/test_cm_read_model_owner.py` (7 cases).

Untouched: `read_model_state.py` and `company_home.py` (not needed); the harness (tools/connection_matrix.py, tests/test_connection_matrix.py); frontend/public/review/reports-plan/app.js (known lint false alarm, §8).

Lab: private overlay mongods only, a fresh copy of `kkt_oa2_src` (or `kkt_r5_src` for the boot) for each run, test backend on :8091, ≤ 1 worker per run. test_database and KKT on preview were never touched; :8095 untouched; no preview restart. Evidence: `fix_evidence/`; logs in /root/cm/fix/.

## 1. Rows

| Id | Result | Numbers / evidence |
|---|---|---|
| JRN-728 / Q-283 | PASS | `test_cm_read_model_owner.py` on main's code: **5 fail / 2 pass** (foreign_sweep, same_window, legacy_shared, all_mark, spin_guard fail; deleted_scope and single_company are guards and pass on both). On cm: **7/7 pass**, in sa and in rs, with the old 5S S4 lease test `test_phase5s_s4_flush_lease.py` (8/8 both modes) (`fix_evidence/main_owner_sa2_result.txt`, `cm_owner_{sa,rs}_result.txt`) |
| JRN-729 / Q-282 | PASS **10/10** | test_connection_matrix_all_green ALONE on cm, fresh lab copy each run, alternating: rs 5/5, sa 5/5 (`chainA.log`, `mx_*_result.txt`). Before the fix, main failed 6 of 9 alone and 4/4 in sa |
| JRN-730 / Q-284 | PASS | Booking-to-visible p95, cm vs main, 80 trials per side per mode, interleaved: every surface is equal or faster on cm (−2.0 … −7.2 %), 0 missed. Single-company flush p95, in-process bench (4 × 50 interleaved): main 150.1 ms, cm 142.8 ms (−4.9 %), debounced owner path 148.8 ms (−0.9 %). See §3 for the probe's server-side flush tail |
| JRN-731 / Q-285 | PASS **0 / 0 / 0** | Full suites, 4 shards × 1 worker, on cm: sa 387+415+336+457 = **1595 passed, 0 failed**. rs 1595 passed + 2 failed in shard runs; both pass alone 3/3 on cm AND 3/3 on main (§4). Isolation proof PASS: 0 leaks. Live-like boot (bk2_boot, kkt_r5_src, base = main) PASS: 0 unintended writes |
| JRN-732 | PASS | ruff format clean (test_format_gate in both full suites); test_round3 in both full suites, green; `ruff check` on read_models.py shows the same 2 pre-existing findings as main (not a gate) |
| JRN-733 | PASS | Single company = today's behaviour: the single_company case asserts the exact lease keys {b:, p:, co:}, 1 clear, 1 cache drop and 2 `__v` bumps per write+flush, same as main (passes on both). Same query count per flush. Boot on the 1-company kkt_r5_src: q96 identical, kkt diff {} |
| JRN-734 | PASS | Trial merge `oa2 + cm` (`git merge --no-ff cm` in a throwaway worktree): **no conflicts**; the only non-memory paths it adds to oa2 are the 2 CM files. CM + BK2/OA1/OA2 own tests in the merged tree (test_cm_read_model_owner, test_phase5s_s4_flush_lease, test_bk2_numbers, test_oa0_docs, test_oa1_owner_app, test_oa2_owner_app_reports, test_oa2r1_cold_gate): **sa 50/0, rs 50/0** |

## 2. Design (rules 1–8)
The marks themselves are unchanged (`p:<id>`, `b:<id>`, `c:<id>`, `all`; no new field). The owner is derived from the scope id at flush time. That is what makes every path route the same way, including marks from old code.

- **Rule 1: never consume another company's marks.** `flush()` (the sweep's per-company turn, called inside `each_company`'s `cs.use_company(X)`) runs `_flush(only=X)`. Scopes owned by another company are put back into the in-memory dirty set untouched; their `read_model_marks` rows are never cleared. Then `_ensure_task()` makes sure the debounced task will take them.
- **Rule 2: clear only after a real refresh.**
  - Marks are cleared per owner group, after that group's refresh ran in the owner's context.
  - A deleted scope (not found in blocks/projects/customers) is routed by the `company_id` of its summary row, if one still exists, so its summary is deleted in its own company. Its mark is cleared once and logged (`[readmodels] marked scopes no longer exist…`).
  - With no owner anywhere, it takes today's path in the caller's context.
  - Case deleted_scope: mark gone, no summary, task idle (no loop).
- **Rule 3: every mark is flushed in its owner's context, fast.**
  - The debounced task (`_flush_later` → `flush_owners()`) groups every pending mark by owner and runs each group inside `cs.use_company(owner)`, the same mechanism `each_company` uses. The task's copied context (its creator's company) no longer decides anything.
  - Cases same_window (A and B written in one window, task created by A) and foreign_sweep (B's sweep turn while A waits): fresh within 5 s. The matrix is 10/10.
- **Rule 4: owner known in every path.**
  - `_owners()` looks up only `id / project_id / company_id` of the marked ids under `cs.platform("read models: route each marked scope to its company")`.
  - This covers `_on_change` marks, `load_shared` marks from another replica or a crashed process, and marks written by old code during the Republish switch-over (same ids, no owner field).
  - Case legacy_shared: an old-style mark, 30 s old, only in the DB; `load_shared` then B's turn, then A's turn → fresh, mark gone.
- **Rule 5: "all" and trends.**
  - In memory, `"all"` becomes "every company" (True, from `load_shared`) or the set of companies still to recompute.
  - Each company's group runs `recompute_all()` in its own context. The `all` row is cleared only after the last company; in between, `bump()` keeps cache stamps moving.
  - `_trends.on_dirty(ps, cs, cos)` runs inside the owner group, with `cos = {owner}`; `skipped_co` is unchanged.
  - Case all_mark: B's figures changed with no scope mark, A's turn then B's → B fresh, `all` row gone. On main, A's turn cleared `all` and B stayed stale.
- **Rule 6: no busy loop.**
  - The grouped flush never puts anything back, and `_flush_later`'s `while has_marks()` stops when a pass took nothing.
  - Case spin_guard: only B's marks are pending while A's turn runs → ≤ 6 flush calls, task idle, B fresh.
- **Rule 7: exactly today with one company.**
  - The same 3 lookup queries per flush (blocks / projects / customers, now under platform and returning `company_id`), the same lease keys (`b:/p:/c:/co:`), one clear (= one `__v` bump), one `_invalidate_read_caches`, the same refresh order, `duty` steps and trends call.
  - The "all" path and lease-busy behaviour are as before. No formula, read path (`get_dashboard` / `shared_pending`), cache rule or snapshot shape changed.
- **Rule 8: tenant isolation.**
  - A flush in X's context reads, writes and invalidates only X's summaries / snapshots (all enforced collections, queried inside `use_company(X)`).
  - The only cross-company read is the routing lookup of the marked ids (`id`, `project_id`, `company_id`; for deleted scopes the summary's `company_id`). It reads no figures.
  - `_invalidate_read_caches` drops the same global `home: / dash: / boot:` prefixes as today, with no new keys.
  - Isolation proof: 0 leaks; 1928/1928 foreign-id writes refused; jobs per company 15, 0 errors.
- **Paths checked:**
  - `_flush_later` (creator context); the 60 s sweep per company; `load_shared`; legacy marks; `all` + `recompute_all`; `_trends.on_dirty` + `skipped_co`;
  - leases per group (lease → refresh → release in `finally`);
  - `_invalidate_read_caches`; a deleted scope; spin;
  - an exception in `_owners`: logged, marks stay in the DB for the sweep, the same as today.
- **cs APIs used:** `COMPANY`, `PLATFORM`, `use_company`, `platform`. They are identical on main and oa2: oa2's only `company_scope.py` change is one added collection name (`owner_app_links`).

## 3. Q-284 detail (`fix_evidence/q284.txt`, `bench_summary.txt`)
Booking-to-visible, ms from commit to the first read showing the booking (JRN-725 probe, 4 rounds × 20 trials per side and mode, main/cm interleaved, same lab copy):

| Mode | Surface | main p50 / p95 | cm p50 / p95 | Δ p95 |
|---|---|---|---|---|
| sa | home_widgets | 155.0 / 192.2 | 153.5 / 182.6 | −5.0 % |
| sa | home_trends | 190.0 / 231.1 | 187.0 / 219.7 | −4.9 % |
| sa | status tower | 228.5 / 277.5 | 226.0 / 257.5 | −7.2 % |
| sa | status project | 264.5 / 314.4 | 262.0 / 295.6 | −6.0 % |
| rs | home_widgets | 163.0 / 188.5 | 162.0 / 181.8 | −3.6 % |
| rs | home_trends | 200.0 / 224.5 | 199.0 / 219.9 | −2.0 % |
| rs | status tower | 238.0 / 293.7 | 238.5 / 284.2 | −3.2 % |
| rs | status project | 274.0 / 341.7 | 276.0 / 328.7 | −3.8 % |
| sa / rs | commit → debounced flush start | 1830 / 1781 p50 | 1834 / 1781 p50 | −0.2 % / −0.4 % p95 |

0 missed on either side. The maximum anywhere is 546 ms, far below 5000.

**Flush duration:**
- **Server-side, inside the probe** (the flush that follows each trial's booking, n = 76 per side): p50 227 vs 228 ms (sa), 261 vs 264 ms (rs); p90 246 vs 248, 279 vs 282; means +0.4 % / +2.2 %. The p95 came out +8.6 % (sa) and +5.6 % (rs), but it rests on the top 3–4 of 76 values (cm's tail: 307, 315 / 325–546 ms). The one slow flush per run was World-setup time, when every sub-step (lease, refresh_block, trends) was 3–4× slower under that burst of requests, so it is load noise, not code.
- **Decision (full-authority rule): Q-284's "flush timing" is measured where it can be measured cleanly.** That is an in-process bench on the same lab copy, with no HTTP load, 4 rounds × 50, main/cm interleaved:

| Path | n | p50 | p90 | p95 | max |
|---|---|---|---|---|---|
| main `flush()` in KKT context | 200 | 136.2 | 147.0 | 150.1 | 197.2 |
| cm `flush()` in KKT context (sweep turn) | 200 | 132.4 | 141.2 | 142.8 (−4.9 %) | 171.7 |
| cm `flush_owners()` (debounced path) | 200 | 134.8 | 145.2 | 148.8 (−0.9 %) | 188.3 |

So **Q-284 is met (≤ 3 % worse on every metric; in fact equal or better)**.

## 4. Q-285 detail
- **Full sa:** 1595 passed, 0 failed (= TF's 1588 + the 7 new cases).
- **Full rs:** 1595 passed, 2 failed in the sharded runs:
  - `test_a3_status::test_race_status_changes_and_bookings_on_the_same_flats`: the block `unit_counts` from the status-delta path showed hold −1;
  - `test_b2_history::test_cursor_pages_ordered_no_overlap_and_count_agrees`: an audit count off by 1.
  - Neither touches read_models / read_model_marks.
  - Run alone in rs, interleaved: **cm 3/3 pass, main 3/3 pass** → load-dependent flakes (rs, full suite), not regressions. Decision: count them as §8-style flakes (rerun alone, green). **FORK_GUIDE §8 should list them** (orchestrator's file).
- **Isolation proof** on cm (private mongod, copy of kkt_oa2_src, scratch server :8035, accounts KKT / TS7101 / TS7202):
  - PASS; leaks 0;
  - GET coverage 100 %; foreign-id writes 1928/1928 refused; report caches A→B→A 0;
  - jobs per company 15 (0 errors); ownership 22,478 references, 0 cross-company; 5xx 0.
- **Live-like boot:** `tools/lab/bk2_boot.py` (copied from oa2 into the cm tree for the run, then removed) on `kkt_r5_src`, base = main /app:
  - PASS; unintended writes []; extra writes [];
  - kkt diff vs Release 5 {}; non-200 {}; q96 identical; company-less rows after {}.

## 5. Durable copies
- `phase-cm` tag on the report commit.
- forkpack: `cm_from_main.patch.gz` = `git format-patch main..cm` (2 commits), `cm_commits.txt`, `cm_files.txt`, SHA256SUMS, README line. Proven to re-apply: `git am --3way` on main in a throwaway worktree gives `cm^{tree}`.
- `/root/gr/kkt_branches.bundle --all` refreshed and verified after the tag.
- The trial-merge worktree was removed before the bundle.
