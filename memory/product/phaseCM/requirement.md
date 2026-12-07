# Phase CM: Find out why the connection matrix goes red when run alone

- Version: phase-cm (diagnosis first. A fix only after the orchestrator decides, in its own commit)

## Goal
`test_connection_matrix_all_green` (the F-42 gate, REQ-67…73: every action × every surface must move exactly by that action, and read models must be fresh within 5 s) failed when run ALONE during the TF wrap-up after fork #4. It failed in 2 of 3 runs on main (rs #1 and sa; rs #2 passed).
- **Signature:** at "stage complete → bills" × home_widgets / home_trends / status_counters, bookings went 95 → 96, agreement value rose +₹42 L (62249400000 → 62669400000), and available flats went 173 → 172. The pre-fork full_rs failure had the same +1 booking / +₹42 L signature, but at the "payment UPI" cell.
- **The builder's reading:** the baseline `_settled()` in backend/tools/connection_matrix.py (drain after-commit, then 2 equal reads 3.5 s apart, 30 s cap) is taken before the Home and counter read models include the setup's own fresh booking.
- **Not caused by TF:** TF did not touch the test, the tool or conftest, and the app code = R7 (GR3 class d = 0). The interleaved pre-TF control run on old 95ea52b gives the rate on R7 code (FORK_GUIDE §8 has called this "a stray booking write" since before Release 7).

This matters beyond tests. If Home or the counters really show a new booking LATER than 5 s, a user sees stale figures on Home (REQ-70). So the cause must be KNOWN before anything is changed.

## Decisions (orchestrator)
- **Step 1 = diagnosis only, no code change.** It runs on a private overlay mongod with a fresh kkt_oa2_src copy (never test_database, never KKT on preview), on main's tree.
- **Find the extra booking.** Record its id, created_at, created_by/source, and which cell's setup (or which background job) made it, against a timeline of the matrix run: each cell's setup start/end, the baseline reads, the act, and the after reads.
- **Measure freshness directly.** In 20 trials, create one booking (lab copy) and measure ms from the write's commit to the moment each of home_widgets, home_trends and status_counters shows it. Record p50, p95 and max per surface. Also record the after-commit queue depth and the debounce/flush timings at that moment.
- **Rule for what comes next (the orchestrator decides after reading the diagnosis):**
  - (H) Harness timing: the booking is the cell's own setup booking, and every surface shows a fresh booking within 5 s (p95). Then the fix is in the harness only. The baseline waits until the setup's own booking is visible on every surface (a positive condition), not just until 2 reads are equal. Tests/tools only, on main, before the merges.
  - (A) App freshness: any surface shows a fresh booking later than 5 s (p95), or the read model can miss it. Then it is an app issue. STOP and report; no app fix without an orchestrator decision.
  - (B) Background writer: a job or sweep (for example the demo refresh, the company-stamp sweep or a seed) wrote the booking during the run. Then the fix is to isolate that job in the lab test run (test config only). Report which job, and whether it can also run on live.
- **Pocket isolation:** CM does not touch the stack branches, KA or any file the stack changes. The CM fix files (backend/tools/connection_matrix.py, backend/tests/test_connection_matrix.py) are not in forkpack/stack_files.txt.
- **Side effect to keep:** the test rewrites the tracked `memory/qa/phase2/connection_matrix.md`. Restore it after each diagnostic run.

## Functional requirements
- REQ-1251 [event] When the diagnosis runs, the system shall identify the extra booking's id, creation time and creator.
- REQ-1252 [event] When the diagnosis runs, the system shall name the cell setup or background job that created the extra booking.
- REQ-1253 [event] When the diagnosis runs, the system shall report per-surface p50, p95 and max milliseconds from a booking write to its visibility on home_widgets, home_trends and status_counters over 20 trials.
- REQ-1254 [always] The diagnosis shall classify the cause as exactly one of H, A or B with its evidence.
- REQ-1255 [unwanted] If the cause is A, then the pocket shall stop without changing app code.
- REQ-1256 [always] The diagnosis shall keep every tracked file byte-identical to main.

## Quality requirements
```
Q-281  Tag: Home.Freshness
       Scale: ms from a booking write to its visibility on home_widgets / home_trends / status_counters (p95, max)
       Meter: diagnosis script, 20 trials on a lab copy, 1 worker
       Must: p95 ≤ 5000 ms on each surface (REQ-70)
       Plan: p95 ≤ 2000 ms
Q-282  Tag: Gates.MatrixStable
       Scale: failed runs of test_connection_matrix_all_green alone, after the chosen fix (only if H or B)
       Meter: 5 runs rs + 5 runs sa, fresh lab copy each run
       Must: 0 of 10
       Plan: 0 of 10
```

## Fix (decided 2026-12-06 by the orchestrator, owner approved: "Haan, fix banao", CM before KA)
The diagnosis (memory/qa/phaseCM/cm_diagnosis.md, commit 55320a0) found cause **A**.
- `services/read_models.py` `_flush()` takes the process-wide dirty set, whatever company context it runs in.
- The 60 s sweep runs `flush()` once per company (`company_home.each_company`). On a foreign company's turn, `refresh_project`/`refresh_block` return None, because the company lock hides the scope. `read_model_state.clear` then deletes the marks anyway (`read_model_marks` is not company-scoped).
- Nothing is left pending, so Home and the tower/project counters serve the old snapshot until the next write to that tower. Tower summaries have no periodic refresh.
- No data is wrong or leaked; only the derived figures are stale. It can happen on billpe.com whenever it has ≥ 2 companies.

### Behaviour the fix must give (the builder designs the code; these are the rules)
1. **A flush never consumes another company's marks.** A flush running in company X's context refreshes and clears only scopes owned by X. Every other scope stays pending, in memory AND in `read_model_marks`.
2. **A mark is cleared only after a real refresh.** It is deleted only when its refresh ran in the owner's context and found the scope. A scope that truly no longer exists (e.g. a deleted tower) is cleared once, logged, and never loops.
3. **Every pending mark is flushed in its owner's context, fast.** The debounced flush handles marks of every company in the same 2 s window, each group inside its own company context (the `cs.use_company` mechanism that `each_company` uses). So a write in X during a foreign sweep turn, or in the same debounce window as a write in Y, still shows on Home within Q-281. A mark does not wait for the 60 s sweep.
4. **Owner known in every path:**
   - marks made by `_on_change` in a request;
   - marks pulled by `load_shared` from another replica or a crashed process;
   - marks written by a process still running the OLD code during the Republish switch-over (no owner field).
   Untagged or legacy marks must still reach their owner and must never be lost.
5. **The "all" mark and trends follow the same rule.** `recompute_all` / the "all" path and `_trends.on_dirty` never clear another company's pending work.
6. **No busy loop:** `_flush_later`'s `while has_marks()` must not spin when the remaining marks belong to another company.
7. **Exactly today's behaviour with one company:** same figures, same timing, same leases, cache invalidation and `__v` bumps. No formula, read path, cache rule or snapshot shape changes.
8. **Tenant isolation holds:** no flush in X's context reads, writes or invalidates Y's summaries, snapshots or cache keys, beyond what today's code already does.

### Decisions
- **Branch `cm` from main HEAD (55320a0 or later docs), worktree /root/cmwt.** Files: `backend/services/read_models.py` and `backend/services/read_model_state.py` (plus a minimal touch in `services/company_home.py` only if rule 3 needs a helper). Plus new tests `backend/tests/test_cm_read_model_owner.py`.
  - None of these files is in forkpack/stack_files.txt.
  - The stack DOES change `backend/core/company_scope.py`, so the fix must use only `cs` functions that exist and behave the same on both main and oa2.
- **Merge order:** bk2 → oa1 → oa2 → ka → **cm** (last). Before tagging, a trial merge of cm onto oa2 (and onto ka once it exists) in a throwaway worktree must be conflict-free, with the CM tests + OA2/BK2 own tests green.
- **The bug must be proven first:** the new regression tests are written from the diagnosis repro. They FAIL on main's code (show it) and PASS on cm.
- **The harness stays unchanged:** tools/connection_matrix.py and test_connection_matrix.py are not edited. The matrix going green must come from the app fix alone.
- **No other cleanup:** the lint false alarm on `frontend/public/review/reports-plan/app.js` (globals from charts.js) is a pre-existing R7 file. It is NOT edited; it is recorded as known in FORK_GUIDE §8.

- REQ-1257 [unwanted] If a flush runs in company X's context, then the read model shall leave every scope owned by another company pending in memory and in read_model_marks.
- REQ-1258 [event] When a refresh in the owner's context finds the scope, the read model shall clear that scope's mark.
- REQ-1259 [unwanted] If a scope no longer exists in its owner's company, then the read model shall clear its mark once and log it.
- REQ-1260 [event] When marks of several companies are pending in one debounce window, the read model shall flush each company's marks inside that company's context.
- REQ-1261 [event] When a booking is written in KKT during a foreign company's sweep turn, Home and the tower and project counters shall show it within the Q-281 budget.
- REQ-1262 [event] When marks without an owner come from another replica, a crashed process or old code, the read model shall flush them in their owner's context without losing any.
- REQ-1263 [unwanted] If only another company's marks remain, then the debounced flush shall not loop or spin.
- REQ-1264 [always] With a single company, the read model shall give the same figures, timing, leases, cache invalidations and version bumps as before the fix.
- REQ-1265 [always] The read model shall never read, write or invalidate another company's summaries, snapshots or cache keys from a flush in X's context.
- REQ-1266 [always] The fix shall keep every check of test_connection_matrix_all_green and every other existing test unchanged.

```
Q-283  Tag: ReadModel.NoLostMarks
       Scale: KKT writes whose Home / tower / project figures are still stale 5 s later, under forced foreign-sweep collisions and same-window two-company writes
       Meter: test_cm_read_model_owner.py (deterministic: the diagnosis repro + same-window + load_shared legacy mark + deleted scope + "all" + spin guard), lab copy; run on main (must fail) and on cm (must pass)
       Must: 0 on cm (and > 0 on main, proving the test bites)
       Plan: 0
Q-284  Tag: ReadModel.Speed
       Scale: p95 ms of a single-company flush, and of booking-to-visible on home_widgets / home_trends / status_counters, cm vs main
       Meter: the JRN-725 freshness probe (20 trials × sa + rs) + flush timing, same lab copy, interleaved
       Must: ≤ 3 % worse than main on every metric (p95 over 5000 ms anywhere = fail)
       Plan: equal within noise
Q-285  Tag: ReadModel.Regression
       Scale: failures in the full backend suites on cm; tenant-isolation leaks; live-like boot errors
       Meter: 4 shards × 1 worker, sa + rs, lab copy; the isolation proof suite; tools/lab/bk2_boot.py --src kkt_r5_src
       Must: 0 / 0 / 0 (FORK_GUIDE §8 flakes rerun alone)
       Plan: 0 / 0 / 0
```
Q-282 now applies to the fix (cause A): 10 of 10 alone (5 rs + 5 sa), fresh lab copy each run, on cm.
