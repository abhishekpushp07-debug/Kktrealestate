# Phase A1-a — Powerful reports shell + FIN-1 Money Position (tag `phase-a1-a` at 9adeb25)

## Golden-rule checklist (golden_rules.md re-read before and after)
- Protect what is built:
  - Classic Reports and Universal are untouched.
  - Harness: 302 responses, 0 differences (base 078a067).
  - No startup writes. Jewels are assigned lazily on first use.
  - Live is untouched until the owner's Republish.
- Small pocket: A1-a only. FIN-2…5, PDF, Excel and caching are not started.
- Capacity: no claim made in this pocket. The load lab and Q-128 come in A1-d.
- Proven vs not proven: see Gates below. The independent tester is scheduled after A1-b, per the owner.

## Gates
- Harness: 0 differences, 0 added fields. There are 8 order-only lists (tied sort keys).
- Tie-out: 0 failed. oldmodel: 8/8. Q-96: IDENTICAL.
- CI build: CLEAN. Served == fresh: 9adeb25, main.b6f84d81.js. Deployment check: PASS.
- Standalone suite: 1339 passed and 4 failed.
  - Known baseline failure: `test_f5_project_statement_needs_project`.
  - `test_backup_needs_permission`: a load-timing failure (expiry measured 886 s after a slow fixture). It passes alone.
  - `test_compact_booking_rows`: a parallel race (another test added a booking between two calls). It passed in the replica-set run.
  - The A1 jewel test was too strict for parallel test data. The test is fixed and passes.
- Replica-set suite: 1342 passed and 2 failed.
  - Known baseline failure: f5.
  - The A1 jewel test (46 test towers is more than the 12 jewels). Fixed: towers stay unique inside a project. A 46-tower simulation passed.

## Files
- `backend/reports_powerful/__init__.py`
- `backend/reports_powerful/base.py`
- `backend/reports_powerful/fin1.py`
- `backend/routers/powerful.py`
- `backend/services/jewels.py`
- `backend/db.py`
- `backend/server.py`
- `backend/tests/test_phase_a1a_powerful.py`
- `backend/tests/test_audit_history.py`
- `backend/security/permission_matrix.json`
- `backend/docs/openapi/v1.json`
- `backend/docs/index_snapshot.json`
- `backend/tools/lab/powerful_shots.py`
- `frontend/src/apps/erp/ErpApp.jsx`
- `frontend/src/pages/ReportsV3.jsx`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `frontend/src/pages/powerful/Fin1.jsx`
- `frontend/src/components/powerful/Shell.jsx`
- `frontend/src/components/powerful/FilterBar.jsx`
- `frontend/src/components/powerful/SavedViews.jsx`
- `frontend/src/components/powerful/SegmentCard.jsx`
- `frontend/src/components/powerful/RoyalTable.jsx`
- `frontend/src/components/powerful/Drill.jsx`
- `frontend/src/components/powerful/theme.js`
- `frontend/src/lib/pwcharts.js`
- `frontend/src/styles/powerful.css`

## Evidence
- Gates: `/root/kkt_qa_archive/phase-a1/a1a_gates3/`
- Screenshots at 390 px and desktop: `/root/kkt_qa_archive/phase-a1/shots2/`, `shots3/`
