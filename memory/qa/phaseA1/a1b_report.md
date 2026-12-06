# Phase A1-b: FIN-2 Collections + FIN-3 Dues & Ageing (tag `phase-a1-b` at 7702fdd)

## Golden-rule checklist (refined rules re-read before and after)
1. **Protect what is built:**
   - Classic reports and Universal show 0 differences in the harness (302 responses, base 51b6089).
   - `definitions._allocate` now uses the shared `open_lines`, and its results are unchanged (harness 0 differences, tie-out 0).
   - Live is untouched until the owner's Republish.
2. **Small phase:** A1-b only. FIN-4/5, PDF, Excel and caching are not started.
3. **10,000 users:** no capacity is claimed. The load lab comes in A1-d.
4. **Never stop:** there were no blockers. No new costs.
5. **Best work:** every gate below is the result of the final commit.

## Built
- **FIN-2 Collections:**
  - Period presets and a custom period.
  - Filters for mode, bank, cleared / in hand / bounced, and received by.
  - Six cubes: Collected, Last period, Receipts, Average, Cheques in hand, Home-loan money.
  - Stacked bars by mode (day, week or month).
  - Day book (Σ days = period total), Bank-wise (equals the classic Bank-wise Receipts), Cheques (in hand and bounced on their own lines), and Modes.
- **FIN-3 Dues & Ageing:**
  - Bands: Not due, 0–30, 31–60, 61–90, 90+, and Other bills (no due date).
  - Total due ties to the FIN-1 Balance due through "advance on another share".
  - Band drill opens the bills behind the figure.
  - Top 10 debtors. Customers show oldest bill, age, last payment, next due, phone (tap to call) and agreement.
  - Six month-end trend.
- **FIN-1:**
  - Refunds owed cube (REQ-758). It equals the classic Cancelled report's pending refunds.
  - Real As-of: every figure comes from ledger lines dated on or before the day (equal to `booking.summary` for today on all 88 bookings).
- Every cube drills.
- Account-only: P5 keys are stripped, and only Account/Other shares are shown.

## Gates
- Harness: 0 differences. Tie-out: 0 failed. oldmodel: 8/8. Q-96: IDENTICAL.
- CI: CLEAN. Served == fresh: 7702fdd, main.0d72186e.js. Deployment check: PASS.
- **Standalone suite:** 1348 passed and 1 failed (the known baseline `test_f5_project_statement_needs_project`).
- **Replica-set suite:** 1350 passed and 1 failed (the same baseline f5).
  - The first replica-set run's runner process died at 95%. It was rerun on the same commit.
- **Flaky tests made deterministic (test isolation only):**
  - Backup link: lifetime is measured from when the link was handed out.
  - Compact list: compared against two identical full reads around it.
  - Two website-publish tests are serialized with a file lock.
  - The two Account-only tests share one locked role switch.

## Files
- `backend/reports_powerful/base.py`
- `backend/reports_powerful/fin1.py`
- `backend/reports_powerful/fin2.py`
- `backend/reports_powerful/fin3.py`
- `backend/routers/powerful.py`
- `backend/services/definitions.py`
- `backend/docs/openapi/v1.json`
- `backend/tests/conftest.py`
- `backend/tests/test_phase3v_a.py`
- `backend/tests/test_phase5s_s2.py`
- `backend/tests/test_phase_3.py`
- `backend/tests/test_round3.py`
- `backend/tests/test_phase_a1a_powerful.py`
- `backend/tests/test_phase_a1b_powerful.py`
- `backend/tools/lab/seed_a1_tester.py`
- `frontend/src/components/powerful/Drill.jsx`
- `frontend/src/components/powerful/FilterBar.jsx`
- `frontend/src/components/powerful/Shell.jsx`
- `frontend/src/pages/powerful/Fin1.jsx`
- `frontend/src/pages/powerful/Fin2.jsx`
- `frontend/src/pages/powerful/Fin3.jsx`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `frontend/src/styles/powerful.css`
- `memory/PRD.md`

## Evidence
- Gates: `/root/kkt_qa_archive/phase-a1/a1b_gates3/`
- Screenshots: `/root/kkt_qa_archive/phase-a1/shots_b2/`
