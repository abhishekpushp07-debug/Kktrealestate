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

## HA-r1 addendum (2026-12-08, from e2e iteration_78): sign-in entries
**Found:** `GET /history/{id}/around` returns `items: []` for "Signed in" entries (17/17 in TS7101).
- `rows_where()` searches only the change collections (PHASES `coll`), never the sign-in collection (`lcoll`).
- The person is taken as `r.get("actor_id")`, but sign-in rows carry `user_id`, so it queried `actor_id: None`.
- This is an R7 behaviour that HA's REQ-1313 now makes visible.

**Decided behaviour (simplicity first, reuse what exists):**
1. The person = `actor_id or user_id` (as services/history.py:340 already does).
2. When no person is known (e.g. a failed sign-in by an Unknown identifier), the list holds ONLY the clicked entry. It never matches `actor_id: None` / system rows.
3. "Around" covers everything that person did in the window: their change rows AND their sign-in/sign-out rows (sign-ins are History entries since B2b REQ-925). They are merged by time with the same centred selection (the nearest ≤ 150 before / ≤ 150 after, the clicked entry always included) and shaped by the existing `shape()` (shape_login for sign-ins).
   - Reuse the existing two-collection query pattern of `page()` (line 238) rather than a new one.
4. The privacy/P5 filter, company scoping and the response shape are unchanged.
   - For windows with no sign-ins of that person, the response stays byte-identical to HA.
   - Windows that now gain the person's sign-in rows are the intended change; list how many in the A/B.

- REQ-1317 [event] When the clicked History entry is a sign-in or sign-out, the "around" list shall include it.
- REQ-1318 [always] The "around" list shall include the person's sign-in and sign-out entries in the window next to their changes.
- REQ-1319 [unwanted] If the clicked entry names no known person, then the "around" list shall hold only the clicked entry.
- REQ-1320 [always] The "around" list shall never include another person's or a system entry because a person id is missing.

- id: JRN-774
  steps: in a lab copy, open "around" for a Signed in, a Signed out, a Sign-in failed (known person) and a Sign-in failed (Unknown) entry, on main and on ha-r1
  expected: on main the list is empty (FAIL). On ha-r1 the clicked entry is always present; the known-person lists also show that person's changes and sign-ins in ±30 min; the Unknown one shows only itself
- id: JRN-775
  steps: open "around" for change entries, main vs ha-r1 A/B, plus the full suites 4×1 sa + rs + shuffled, isolation, boot, static; merge with the MG gate (outside 18:55–19:10 UTC)
  expected: byte-identical wherever the person had no sign-ins in the window; otherwise only the person's own sign-in rows are added; 0 failures; 0 leaks; tag phase-ha-r1-merged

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
