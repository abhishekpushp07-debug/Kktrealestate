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
