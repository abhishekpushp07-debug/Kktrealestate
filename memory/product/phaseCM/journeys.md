# Phase CM journeys (connection matrix red when run alone)

- id: JRN-724
  steps: run the matrix test alone on a lab copy with a timeline recorder on; find the extra booking that turned the "stage complete → bills" (or "payment UPI") cell red
  expected: the report names the booking id, created_at, created_by/source, and the cell setup or background job that made it, placed on the run's timeline (setup, baseline reads, act, after reads)

- id: JRN-725
  steps: create one booking 20 times on a lab copy and time when Home widgets, Home trends and the status counters first show it
  expected: p50, p95 and max per surface are reported. If any p95 is over 5000 ms, the cause is A and the pocket stops

- id: JRN-726
  steps: read memory/qa/phaseCM/cm_diagnosis.md
  expected: the cause is classified as exactly one of H (harness timing), A (app freshness) or B (background writer), with the evidence, and with whether the same thing can happen on billpe.com. No tracked file changed (git status clean apart from the new report)

- id: JRN-727
  steps: (only after the orchestrator approves a fix for H or B) run the matrix test alone 5 times in rs and 5 times in sa, fresh lab copy each time
  expected: 10 of 10 green; the test's cases and expected outcomes are the same as before (no check removed or weakened); test ids unchanged

## Fix journeys (owner approved, 2026-12-06)

- id: JRN-728
  steps: run backend/tests/test_cm_read_model_owner.py on main's code, then on branch cm (lab copy)
  expected: on main at least the foreign-sweep case FAILS (Home / tower summary stale, mark gone), which proves the test bites. On cm every case passes: foreign sweep turn, same-window two-company writes, a legacy mark with no owner pulled by load_shared, a deleted tower, the "all" mark, and the spin guard

- id: JRN-729
  steps: on cm, book a flat in KKT while the sweep is on another company's turn (forced), then read Home, Home trends and the tower/project counters
  expected: the new booking shows on every surface within the Q-281 budget, with no wait for the next sweep or a second write

- id: JRN-730
  steps: on cm, write in company Y and in KKT inside the same 2 s window, then read both companies' Home
  expected: both companies' Home figures are fresh within budget. Neither company's flush touched the other's summaries, snapshots or cache keys

- id: JRN-731
  steps: run test_connection_matrix_all_green ALONE 5 times in rs and 5 times in sa on cm, fresh lab copy each run (harness files unchanged)
  expected: 10 of 10 green (Q-282)

- id: JRN-732
  steps: run the JRN-725 freshness probe and the flush timing on cm and on main, interleaved, 20 trials × sa + rs
  expected: every p95 on cm is within 3 % of main (Q-284). With one company, the behaviour is identical

- id: JRN-733
  steps: run the full backend suites on cm (4 shards × 1 worker, sa + rs), the tenant-isolation proof, and the live-like boot on kkt_r5_src
  expected: 0 failures (flakes rerun alone), 0 isolation leaks, 0 boot errors (Q-285)

- id: JRN-734
  steps: trial-merge cm onto oa2 (and onto ka once it exists) in a throwaway worktree, then run the CM tests and the BK2/OA1/OA2 own tests
  expected: conflict-free; all green; tag phase-cm exists; memory/qa/phaseCM/cm_fix_report.md has one row per JRN-728…734 and Q-282…285
