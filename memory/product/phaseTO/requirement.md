# Phase TO: Test-order leak behind test_phase5s_s4_nightly_heal

- Version: phase-to (tests only unless the root cause is app behaviour)

## Goal
During OA2-r4 (full suites, sa mode), `test_phase5s_s4_nightly_heal` failed. The minimal order mc2_company → oa2r1_cold_gate → nightly_heal reproduces it on main c91f62b as well (before r4). Main's own run passes only because its shard split never puts them in that order. The leftover state is not found yet: the home company, the oldest company, the lock, stamping and env vars are ruled out. This is the same class as OA2-r2(b): a hidden leak between tests. Every gate must be honestly green before Release 8.

## Decisions (orchestrator)
- **When:** run AFTER OA2-r5 is merged, on main's tree (r5's new test file may shift the split again; the minimal order is what counts).
- **Diagnose to the exact state:** bisect inside the 3 files to the minimal failing pair or triple of TEST FUNCTIONS. Then find the exact leftover: module globals in any services/core module (snapshot `vars()` of every loaded module before and after), caches (ttlcache, the r1 single-flight map, the owner-app caches, the gapless counters), contextvars, monkeypatch leaks, background tasks, the event-loop policy, DB rows in the lab copy, settings docs, scheduler state.
- **Decide:**
  - (T) test pollution → fix it in the test that owns the leak, every check kept;
  - (A) app behaviour → the smallest fix in the owning code + a regression test that fails before and passes after.
  The builder has full authority and writes the reasoning down.
- **Where:** branch `to` from main (after r5), merged with the MG method (tag phase-to-merged).
- **Proof:**
  - the minimal order fails before and passes after (sa + rs, 3/3 each);
  - then the full suites 4×1 sa + rs = 0 failures;
  - plus 2 extra full runs with a shuffled shard split (for example, a different pytest-randomly seed or reversed file order, on a lab copy) to catch other hidden order leaks. Any NEW order failure found is diagnosed in this same pocket, the same way.
- **Report:** memory/qa/phaseTO/to_report.md, plus a one-line FORK_GUIDE §8 entry.

## Functional requirements
- REQ-1296 [event] When the diagnosis runs, the system shall name the minimal failing test functions and the exact leftover state.
- REQ-1297 [unwanted] If the leak comes from a test, then the fix shall change only test files and keep every check.
- REQ-1298 [unwanted] If the leak comes from app code, then the fix shall change the owning code minimally with a failing-then-passing regression test.
- REQ-1299 [event] When the fix is merged, the full suites shall pass in both modes and in 2 shuffled orders.

## Quality requirements
```
Q-294  Tag: Gates.OrderFree
       Scale: failures in the full suites 4×1 sa + rs, plus 2 shuffled-order full runs, on main after TO
       Meter: shards.sh on a lab copy
       Must: 0 (FORK_GUIDE §8 load flakes rerun alone)
       Plan: 0
```

## Journeys
- id: JRN-759
  steps: run mc2_company → oa2r1_cold_gate → nightly_heal (the minimal order) on main before and after the fix, sa and rs
  expected: fails before; passes 3/3 in each mode after; the report names the exact leftover state and the class T or A
- id: JRN-760
  steps: run the full suites 4×1 sa + rs and 2 shuffled-order full runs on merged main
  expected: 0 failures; tag phase-to-merged; FORK_GUIDE §8 has the finding
