# Phase HA: History "around" always includes the clicked change

- Version: phase-ha (branch `ha` from main 46472cd; merged with the MG gate)
- Parent: phaseB2/ (REQ-915: "what this person did within ±30 minutes of this change")

## Goal
`GET /api/history/{row_id}/around` (routers/history.py:122–131) asks `H.rows_where(user, {actor_id, created_at in [lo, hi]}, 300)`, which returns the 300 OLDEST rows of the window. When the same person made more than 300 changes in the ±30-minute window, the clicked row (and everything near it) can be missing from its own "around" list. This is a Release 7 bug; the TO shuffled-order suites caught it in `test_b2_history::test_detail_record_story_and_around`.

## Behaviour the fix must give
1. **Centred:** the list is centred on the clicked row. It takes up to 150 rows at or before the clicked row's time (nearest first) and up to 150 after it (nearest first), and the clicked row is ALWAYS included. It is then returned in the same order as today.
2. **Same shape:** `{items, from, to}`, the same row shape, the same P5/permission filtering (H.shape), the same lookups, and the same ±minutes window and limits. If the list was cut on either side, ONE optional additive field (for example `cut: true`) may tell the screen. Decide with simplicity first; the screen change is minimal or none.
3. **No visible change below the cap:** with ≤ 300 rows in the window, the result is byte-identical to today.
4. **Speed:** at most 2 index-backed queries (before + after) instead of 1, with the index use proven (the test_index_audit pattern). p95 within 3 % on a normal window.
5. **Isolation:** the company scoping is unchanged (H.rows_where's user filter).

## Decisions (orchestrator)
- **Files:** routers/history.py (the `around` handler) and, only if needed, a tiny helper in services/history.py. Tests: extend test_b2_history (or add a new test_ha_around.py) with a > 300-row case that FAILS on main and PASSES on ha. Simplicity first: the smallest diff, typed, and LOC/branches reported.
- **Gates:** the new test before/after; test_b2_history sa + rs; the full suites 4×1 sa + rs + 1 shuffled run (0 failures; §8 load flakes rerun alone); index audit; isolation 0 leaks; the live-like boot; static gates.
- **Merge:** MG method (pre-merge-ha, --no-ff, the preview gate with the DB-write diff, tag phase-ha-merged), then the forkpack + bundle.

## Functional requirements
- REQ-1313 [event] When a History entry's "around" list is opened, the system shall always include the clicked entry.
- REQ-1314 [event] When the person made more changes in the window than the limit, the system shall return the entries nearest to the clicked entry on both sides.
- REQ-1315 [state] While the window holds no more entries than the limit, the system shall return exactly today's result.
- REQ-1316 [always] The "around" list shall keep today's permission filtering, company scoping and row shape.

## Quality requirements
```
Q-299  Tag: History.AroundCorrect
       Scale: "around" lists (> 300-row windows) missing the clicked entry; byte differences vs main for ≤ 300-row windows; p95 change
       Meter: the HA test + harness History responses + the speed probe, lab copy
       Must: 0 / 0 / ≤ 3 %
       Plan: 0 / 0 / equal
```

## Journeys
- id: JRN-771
  steps: on a lab copy, a person makes 400 changes within 30 minutes; open "around" on change #350
  expected: on main, change #350 is missing (FAIL); on ha, it is in the list with its nearest neighbours on both sides (PASS)
- id: JRN-772
  steps: open "around" on a normal entry (≤ 300 in the window), main vs ha
  expected: byte-identical response; same speed within 3 %
- id: JRN-773
  steps: run the full suites 4×1 sa + rs + 1 shuffled run, the index audit, the isolation proof, the boot, the static gates; then merge with the MG gate
  expected: 0 failures, index used, 0 leaks, clean boot; tag phase-ha-merged; the forkpack rebuilds main exactly
