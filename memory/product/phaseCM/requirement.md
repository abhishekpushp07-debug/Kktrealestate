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
