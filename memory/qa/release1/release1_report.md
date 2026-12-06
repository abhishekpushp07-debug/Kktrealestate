# phase-release-1: final pre-publish gate (base phase-rc-r2)
Preview only; live untouched until the owner Republishes.

## Gate fixes (approved by root)
- The permission matrix is regenerated for `GET /api/powerful/headlines`. Data only.
- Each headlines item now carries `kind: money | percent | count`, with money values in paise exactly like the other Powerful APIs. The frontend switches on `kind`, so no "paise" literal is left; the rupees-only lint is unchanged.
  - The RC headline tests pass, including "each headline equals its report" for admin and accounts.ao.
  - The OpenAPI snapshot needed no change.
- **The flaky `test_business_day::test_a_picked_date_is_kept`, with the cross-test cause found:**
  - `test_story_behaviours::test_rate_card_create_activate_apply_to_available` re-prices every Available SGH flat, and that includes the business-day module's own tower.
  - Its `load_sensitive` lock is per test, so it can land between this module's fixture (which read the price) and the booking test. The stale price then looks like a discount, hence the 422 asking for a discount reason.
  - Fix (test only): `_book` re-reads the flat's list price at booking time.

## Gates
| gate | result |
|---|---|
| Standalone FULL suite | 1395 passed, 1 failed: only the historic `test_phase3f_engine::test_f5_project_statement_needs_project` |
| Replica-mode subset (Powerful A1/A2, R1 role sync, R2 booking-save race, RC), at phase-rc-r2 | 55/55 |
| Harness golden vs phase-rc-r2 | 304 responses: 0 differences |
| FIN golden | 396 responses: 0 differences |
| Tie-out / oldmodel / Q-96 (at phase-rc-r2; the later changes are a JSON field name and a test) | 0 failed / 8/8 / IDENTICAL |
| CI build | CLEAN |
| Served == fresh | yes |
| Deployment check | PASS |

## Files
- `backend/routers/powerful.py`
- `backend/security/permission_matrix.json`
- `backend/tests/test_business_day.py`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `memory/qa/release1/release1_report.md`

## End
