# Phase S1: Capacity for 10,000 staff, measured (no app change)

- Version: phase-s1 (branch `s1` from phase-release-8, worktree /root/s1wt). Lab tools and docs only. Nothing merges into main until the R9 batch, and only lab tools/docs are allowed there.
- Feature: F-101 ([overview.md](../overview.md)). Background: MASTER_GUIDE "Track C: Capacity", golden rule 3 ("claim capacity only with test evidence").
- Runs **after OA3a**, alone. No other gate or speed bench may run during S1 (S1 uses the whole CPU and would spoil their numbers, and theirs would spoil S1's).

## Goal
Today nobody knows how many staff BillPe can serve at once. Production runs **1 backend worker**. S1 measures the live code (Release 8) honestly with a ladder of 100 → 1,000 → 10,000 virtual staff on a private lab copy. It also measures the morning sign-in burst and fairness between companies. It then writes the plan for 10,000 staff with numbers. **S1 changes no application file.** Every improvement it finds becomes its own later pocket (S2, S3 …) with its expected gain.

## Decisions (orchestrator; the owner gave full authority)
- **What "10,000 staff at once" means (interpreted, estimate):** 10,000 signed-in staff in the same busy hour. Each does one action every 20–40 s (random think time), so the average is about 333 calls/s.
  - The mix of actions comes from the real History/speed samples of the live-like copy: Home, lists, open a booking/customer, search, reports and about 10 % saves.
  - Saves happen only in the lab copy.
  - 20 owner-app phones per company are mixed in, as in Q-252.
- **Morning burst (interpreted, estimate):**
  - normal: 10,000 sign-ins spread over 10 minutes;
  - worst: 2,000 sign-ins in 1 minute.
  - bcrypt is measured exactly as shipped (same cost).
- **Where:** a lab backend (Release-8 code from the s1 worktree) on a private mongod with the live-like volume copy, plus a second company for the fairness run.
  - Never preview's database, never KKT, never billpe.com.
  - Workers are measured at 1 (what production runs) and at 2 and 4 (what a bigger tier could give), with memory per worker.
- **Reuse first (simplicity, AGENTS.md):** extend the existing tools (`tools/loadtest*.py`, `tools/load_profile.py`, `tools/lab/load_lab.py`, `oa2r4_burst.py`) instead of writing a new framework. Any new tool code is typed and as small as possible.
- **The load generator is honest:**
  - its own CPU, open sockets and send rate are recorded at each step;
  - if the generator saturates before the server does, that step says "not proven", with the limit;
  - extrapolation is allowed only if it is marked as such, with the method.
- **Safety of the machine:**
  - keep disk free ≥ 2 GB (rotate or compress logs);
  - keep pytest-style DB connections within the known ceiling;
  - avoid 18:25–18:30 and 18:55–19:10 UTC;
  - preview /api/health must stay 200 through every run. If preview health fails, stop that step at once and record it.
- **Redis is not added** (it needs the owner's account). The plan says where Redis would help, with numbers, as a future item for the owner.
- **Output:**
  - `memory/qa/phaseS1/s1_report.md` with the full tables;
  - `memory/qa/phaseS1/owner_notes.md` in simple Hinglish;
  - tag phase-s1.

## Functional requirements
- REQ-1337 [always] The S1 report shall contain, for 100, 1,000 and 10,000 virtual staff at 1 worker, the p50, p95 and p99 time in ms, the error %, the calls/s, the server CPU % and the DB connections in use.
- REQ-1338 [always] The S1 report shall contain the same ladder table at 2 and 4 workers, with memory per worker.
- REQ-1339 [always] Every S1 load run shall use a lab backend on a private copy of the live-like data. (interpreted)
- REQ-1340 [unwanted] If the load generator saturates before a ladder step completes, then the S1 report shall mark that step "not proven", with the generator's limit.
- REQ-1341 [unwanted] If a ladder step returns 5xx errors or drops calls, then the S1 report shall name the first failing step, with its cause.
- REQ-1342 [event] When the morning burst runs, the S1 report shall state the sign-ins per second per worker, with the shipped bcrypt cost.
- REQ-1343 [always] The S1 report shall state the sign-in burst design (staff stay signed in on their device, session length) and the numbers it relies on.
- REQ-1344 [event] When one company runs the heavy step, the S1 report shall state a second company's Home p95 next to its p95 when it runs alone.
- REQ-1345 [always] The S1 report shall list the 10,000-staff plan (workers, DB pool, database tier, Redis need), with the measured number behind each line.
- REQ-1346 [always] The S1 report shall list each improvement found as its own future pocket, with the expected gain and the risk.
- REQ-1347 [always] S1 shall change no application file.
- REQ-1348 [always] The S1 owner notes shall say in simple Hinglish how many staff one worker serves today and what 10,000 staff need.
- REQ-1349 [unwanted] If preview /api/health is not 200 during a run, then the run shall stop at once, and the report shall record it.

## Quality requirements
```
Q-305  Tag: S1.Evidence
       Scale: ladder steps (100 / 1,000 / 10,000 × 1, 2, 4 workers) and burst cases that have full numbers or an explicit "not proven" with the reason
       Meter: the S1 lab load tool, 3 trials per step, median trial reported, all 3 kept in evidence/
       Must: 9/9 steps + 2/2 burst cases reported (measured or "not proven" with the reason)
       Plan: 9/9 + 2/2 measured
Q-306  Tag: S1.NoHarm
       Scale: application files changed on branch s1; writes by S1 to preview's database, KKT or billpe.com; preview /api/health non-200 seconds during runs
       Meter: git diff --stat phase-release-8..phase-s1 (only tools/lab, tools/, memory/ paths); a write-count snapshot of preview's database before/after; a 5 s preview health poll during every run
       Must: 0 / 0 / 0
       Plan: 0 / 0 / 0
Q-307  Tag: S1.Fairness
       Scale: % change of the light company's Home p95 while the other company runs the heavy step, vs alone
       Meter: the two-company lab run, 3 trials
       Must: measured and reported with numbers (a miss over Plan becomes a listed future pocket, never hidden)
       Plan: ≤ +25 % (estimate)
Q-308  Tag: S1.Trust
       Scale: capacity claims in the report or owner notes without a measured number behind them
       Meter: orchestrator review of s1_report.md and owner_notes.md, line by line
       Must: 0
       Plan: 0
```
