# Phase A1-b r1: tester iteration_46 fixes (tag `phase-a1-b-r1` at 444dbe8)

## Golden-rule checklist (re-read before and after)
- **Protect what is built:** the harness shows 0 differences (base 7702fdd). Universal and classic reports are untouched. Live is untouched until Republish.
- **Small pocket:** only the 5 tester items, plus test isolation. A1-c is not started.
- **10,000 users:** no capacity claim.
- **Proven vs not proven:** see Gates.

## Fixes
1. **P5 leak for Account-only viewers (HIGH):**
   - The "P5 vs Account" tab is hidden.
   - The P5 definition is removed.
   - Meta lists no P5-mode option.
   - The router strips every key matching p5/cash at any depth, so even zeros are gone.
   - The badge reads just "Account figures".
   - P5-mode receipts are excluded from FIN-2 rows, days, modes and counts. Asking for the mode by code returns nothing.
   - New `tests/test_phase_a1b_r1_leak.py` walks meta, FIN-1/2/3 (with As-of and period variants) and every drill. It fails on p5/cash/counter in any key or value. Customer and flat names that are data are excluded.
2. **Wording:** cash-mode receipts show as "P5 mode" (bank column, mode name, the "Banks + P5 mode = Collected" tie), the same as the app's existing receipt screens.
3. **Drills:** every FIN-2 cube drills. Collected, Receipts and Average open the period's collected receipts; Last period opens the previous period's receipts; Cheques in hand and Home-loan money open their own rows.
4. **Custom period:** a Custom option with From and To on the shared DateInput.
5. **Phone sheets:** the Filter sheet and the drill sheet render in a portal on document.body. At 390×844 the Filter sheet sits at y=127, is 717 px tall, and scrolls inside itself.
- **JRN-420 test, now per booking:** on a booking that owes, one receipt moves FIN-1 received, FIN-1 due, FIN-3 due and FIN-2's list by exactly ₹1,234.

## Test isolation (tests only)
- A1 comparisons re-read until no parallel write falls between the two reads.
- The website GET test takes the publish lock.
- The Masters-ETag stale-money test shares the role lock with the Account-only tests.

## Gates
- Harness: 0 differences. Tie-out: 0 failed. oldmodel: 8/8. Q-96: IDENTICAL.
- CI: CLEAN. Served == fresh: 444dbe8, main.44757b4d.js. Deployment check: PASS.
- **Standalone suite:** 1350 passed, 1 failed (baseline f5).
- **Replica-set suite:** 1351 passed, 1 failed (baseline f5).
- **Earlier replica-set runs during r1** showed intermittent parallel-write races in other tests:
  - catalogue ETag
  - stamp probe
  - pagination walk
  - booking discount-reason
  - Each passes alone. In the final run every one of them passed.
- **Runner deaths:** two earlier replica-set runs died at about 95% because `/tmp`, where the runner script lived, was cleared. The runner now lives in `/root`.

## Files
- `backend/reports_powerful/fin1.py`
- `backend/reports_powerful/fin2.py`
- `backend/routers/powerful.py`
- `backend/docs/openapi/v1.json`
- `backend/tests/conftest.py`
- `backend/tests/test_phase_3.py`
- `backend/tests/test_phase5s_s4_stale_money.py`
- `backend/tests/test_phase_a1b_powerful.py`
- `backend/tests/test_phase_a1b_r1_leak.py`
- `frontend/src/components/powerful/Drill.jsx`
- `frontend/src/components/powerful/FilterBar.jsx`
- `frontend/src/pages/powerful/Fin2.jsx`
- `frontend/src/pages/powerful/Fin3.jsx`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `frontend/src/styles/powerful.css`

## Evidence
- Gates: `/root/kkt_qa_archive/phase-a1/a1b_r1_gates2/`
