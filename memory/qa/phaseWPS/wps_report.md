# Phase WPS: website project scope (report)

- Branch `wps` from main 21b9ddf. Code commits 1b1c200 + 72b6c68. Tag `phase-wps`. Not on main; ships with R12.
- The rule each fix adds: a project id from the request must be inside the person's scope, via `ensure_project_access(user, project_id)` → 404 "Project not found". That is the website's existing convention, the same as blocks/grid and flat-cost price. Full-scope people are unaffected (no-op).

## What changed (one line each)
| Route | Was | Now |
|---|---|---|
| GET /inventory/flat-card/{id} | company only | + the flat's project scope |
| GET /inventory/summary?project_id= | the id replaced the scope filter's project list | the id must be in scope (block_id stays inside the scope filter) |
| POST /bookings/breakdown-preview | company only | + the flat's project scope |
| GET /payments/demands, /refunds, /site-visits (+ /export, /calendar), inventory `_flats` (both hold-register and landowner-share screens, on /inventory/reports and /reports, plus inventory-control / masked-inventory) | the override pattern (scope filter, then `q["project_id"] = project_id`) | the id must be in scope |
| GET /bookings/agreement-desk/list, /payment-plan-assignments, /projects/{p}/blocks/{b}/payment-plans, /demands/register, /demands/kpis, /leads, /leads/board, /stage-plans, /payment-plans/structured, /reports/service-sla, /reports/construction-progress, /reports/site-visits, /reports/construction-vs-plan, /reports/discount-register | no scope check of the given id (the probe proved a leak) | the id must be in scope |

## Evidence (scratch copies of the preview DB; tools/lab/wps_probe.py, tools/lab/wps_ab.py; evidence/)
- Sweep (read-only, /root/ka/tools/wps_sweep.py): 37 routes take a project id with no scope helper in their own module (sweep_candidates.json), and 6 functions show the override pattern (sweep_override.json).
- Partner probe. Setup: a one-project person, given every right on the copy so that no 403 hides a route, asks with the id of the busiest other project.
  - The leak test: a 200 that carries ids from the Owner's answer for that project which are not in the partner's own answer, or the Owner's non-empty answer word for word.
  - **main** (probe_main.json): **22 LEAK**, 5 guarded (404: reports_i collections-v2 / outstanding-v2 / cash-vs-account / receivables-forecast / other-charges, through their shared `_…_v2`-style helpers), 10 inconclusive (no rows of the other project in the Owner's answer), 1 skipped (cms `/{coll}`).
  - **wps** (probe_wps.json): **31 → 404, 0 leaks**. 4 inconclusive, still 200: construction upcoming-dues, files list, waivers waiver-register, messaging reminder-log. In each, the Owner's answer holds no rows of the other project on this copy; reminder-log's query keeps the scope filter. 2 answer 422 without their date params (demands calendar, visits availability). cms `/{coll}` skipped.
- Full-scope A/B, main vs wps on one copy: owner, admin and accounts; every project × the 25 by-project routes + every block's payment-plans; 150 flats' card + breakdown.
  - **1,271 of 1,272 byte-equal, + 1 accepted as equal (same values, orchestrator).** The one other is accounts /refunds: the same values, but its `$group` totals come back in another key order. That aggregation's order is not fixed, and the tool now counts such answers as "equal as JSON".
  - request_id / line_id / clock stamps are set aside as fresh per call.
- Partner on wps: 295/295 other-project calls → 404; 119/119 own → 200; 10 skipped where the partner's own role lacks the right.
- Test: tests/test_wps_project_scope.py. A one-project person with every right: 404 on another project's id and 200 on their own, for all 23 by-project routes + block payment-plans + the first 3. Full scope sees all.

## Left for WPF2-scope (FORK_GUIDE)
- Writes that take a project id were not probed: construction payment-plan-assignments POST / stage-sequence PATCH, visits POST, support notices POST.
- Not fixed, because no leak was proven on this copy: the 4 inconclusive routes + cms `/{coll}`. Each needs data of the other project, or a hand probe.

## Full suite (standard: sa, 4 shards × 1 worker, wps 72b6c68)
- 352 passed / 4 skipped; 556 passed; 428 passed / 8 skipped; 429 passed / 2 skipped → **1,765 passed, 0 failed**.
