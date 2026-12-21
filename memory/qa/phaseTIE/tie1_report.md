# TIE1 — Activity live-log tie-out (2/581 rows) · JRN-1236

## Diagnosis (fresh preview copy `kkt_tie_lab`, one lab mongod :27141, server :8065)
- Failing rows: `report [activity] audit actions == audit_logs (live log)` and the roll-up `220 report ties all PASS`.
- Deterministic, not live-log timing: report 29,105 vs raw 29,217 before and after the call (window [29217,29217]).
- The 112 missing rows were exactly `el.*` + `ownerapp.panic` (5 action names: 42 + 21 + 3 + 42 + 4).
- Cause: EL2 law (`core/company_scope.py` `HIDE_EL` / `EL_ACTIONS`): a signed-in non-Owner never reads EL history.
  The tie-out signs in as `admin@kkt.in` (not the Owner) but counted raw `audit_logs` without that visibility.
- App behaviour is correct (probe on the copy: admin sees a plain probe row 1, an `el.*` probe row 0; Owner sees the
  `el.*` row 1). **No app bug, no app change.**

## Law fix (written reason: the raw side must apply the viewer's own visibility; nothing loosened)
- `tools/tieout_reports.py`: raw count for a non-Owner viewer excludes `EL_ACTIONS` (same compiled rule as the app);
  NEW second exact tie: report + EL2-hidden rows == every audit row, inside the same live-log before/after window.
  A missing admin user now crashes loudly instead of defaulting.
- `tools/tieout.py`, `tools/tieout_reports.py`: resolve `backend/` and output paths from their own tree instead of
  hard-coded `/app` (a worktree run silently imported `/app` code and wrote `/app/memory/qa/reports/status.md`).
- `tests/test_tie1_activity_el2.py`: pins the split the tie-out depends on (admin excludes `el.*`, Owner counts it).
  Logic proven on the copy by the same probe; the pytest file runs in the 12.2.6 full gate (box rule: no test server now).

## Result
- Before: 579/581 PASS, 2 FAIL. After: 581/581 PASS, 0 FAIL (`report [activity]` 29,105 == 29,105; 29,105 + 112 == 29,217).
- Format gate: 6 passed.
