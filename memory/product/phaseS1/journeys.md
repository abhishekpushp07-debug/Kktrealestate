# Phase S1 journeys (capacity, measured)

- id: JRN-784
  steps: start the lab backend (Release-8 code, 1 worker) on the private live-like copy; run the ladder 100 → 1,000 → 10,000 virtual staff with the realistic mix (20–40 s think time, ~10 % saves, 20 owner-app phones per company), 3 trials each; repeat at 2 and 4 workers
  expected: s1_report.md has a table per worker count with p50/p95/p99 ms, error %, calls/s, CPU %, DB connections and memory per worker for every step; each step is either measured or marked "not proven" with the generator's limit (CPU, sockets, send rate); the first step with 5xx or dropped calls, if any, is named with its cause

- id: JRN-785
  steps: run the morning burst: 10,000 sign-ins over 10 minutes, then 2,000 sign-ins in 1 minute, with the shipped bcrypt cost, at 1, 2 and 4 workers
  expected: the report states sign-ins per second per worker, the p95 wait for a sign-in, and whether anyone got an error; the sign-in burst design (stay signed in, session length) is written with the numbers it relies on

- id: JRN-786
  steps: run company A at the heavy step while company B does normal light use; compare company B's Home p95 with company B running alone, 3 trials
  expected: the report shows B's p95 alone, B's p95 under A's load and the % change; if the change is over +25 %, a future fairness pocket is listed with its expected gain

- id: JRN-787
  steps: check the branch and the machine after all S1 runs: git diff --stat phase-release-8..phase-s1, the preview database write-count before/after, the preview health poll log, the disk free
  expected: only tools/, tools/lab/ and memory/ paths changed (0 application files); 0 writes by S1 to preview, KKT or billpe.com; preview /api/health 200 for the whole time (or the run was stopped and recorded); disk free ≥ 2 GB

- id: JRN-788
  steps: read s1_report.md and owner_notes.md line by line
  expected: the 10,000-staff plan lists workers, DB pool, database tier and the Redis need, each with its measured number; every improvement is a separate future pocket with gain and risk; owner_notes.md says in simple Hinglish how many staff 1 worker serves today and what 10,000 need; 0 claims without a number; tag phase-s1 exists and the bundle/forkpack are refreshed
