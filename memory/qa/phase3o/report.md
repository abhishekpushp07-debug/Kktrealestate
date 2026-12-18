# Phase 3O: Account overflow before agreement (report to root before tagging)

Base: main `3112c6e` (published). Commits: `594acd0` (the port of wip/3o `0075c7f`, plus the money-proof and REQ-656 tests,
the conftest log path and the 5S runtime note) and `a661658` (3A billing-rule tests moved to the 3O rule, tie-out laws
updated to 3O, the portal schedule now carries the remark, and `tools/golden_explain.py`). Not tagged yet.

## Port
- I cherry-picked `0075c7f` onto main with no conflicts. I left out its tester-only `e1_tests/*` edits.
- The wip commit had not updated `tests/test_billing_rule_3a.py`, so 6 tests there still asserted the old held rule.
  I updated them to the 3O rule; each change is listed under "Intended changes" below.
- 3T has no effect on the rule. Flat cost and pricing set `account_agreed_paise` / `cash_agreed_paise` at booking.
  The rule only reads those two fields and never re-prices.

## REQ check against current code
| REQ | Where | Evidence |
|---|---|---|
| 651 | `billing_rule.step` (the only formula). It is used by `dues_engine.rule_raise` (raise + demand preview), `BR.projection` (schedule, allotment/cost-sheet PDFs, 3D2 print_schedule, portal schedule via `dues_engine.schedule`), `BR.gst_target` (GST), and `money_ops.reproportion_open_demands` (revision, plan change, transfer) | worked table 10/50/64/70/80/100; the money proof walks the real raise path and checks preview/print = `projection` |
| 652 | Remark stored on the bill (`agreement_remark`, additive). It shows on the booking ledger/bills, Payment dues, Customer 360, the Agreement desk alert, the demand-letter PDF and the portal schedule | PDF text test; **the portal schedule was missing the remark, so I added it in a661658** and tested it in-process |
| 653 | Alert `ACCOUNT_BEYOND_CAP`. It shows on the Agreement desk row, as the Home card count (`account_beyond_cap_count`) and as the booking-page banner | API tests |
| 654 | Every held figure is retired. The one explanatory line replaces it (`BR.before_agreement_line`, PDF + `PaymentSchedule.jsx`) | grep: no `held_until_agreement` / `held_paise` left in app code |
| 655 | No catch-up when nothing is outstanding; the idempotent catch-up stays for any shortfall | `test_agreement_after_overflow_no_catch_up…`: preview catch-up 0/0, bills [] |
| 656 | No migration, nothing at startup, no back-billing. Old-rule stage markers count toward `cum`, so the **next** raise bills the held amount with the remark | `test_req656_…`: a booking held at 70 % (₹60 L + ₹4 L) has a single 80 % bill of ₹16 L Account with the remark |
| 657 | P5 + Account billed = s × D | random 1,000-plan telescope (no early agreement or ask): `ba + bc == s × D` exactly; tie-out 0 failed |

## Money proofs (₹1 Cr: P5 ₹60 L, Account ₹40 L, Cap ₹4 L)
| s | P5 billed | Account billed | remark |
|---|---|---|---|
| 10 % | ₹6 L | ₹4 L | – |
| 50 % | ₹46 L | ₹4 L | – |
| 64 % | ₹60 L | ₹4 L | – |
| 70 % | ₹60 L | ₹10 L | Agreement pending |
| 80 % | ₹60 L | ₹20 L | Agreement pending |
| 100 % | ₹60 L | ₹40 L | Agreement pending |

- GST follows Account billed, so all of it is billed at 100 %.
- API tests on real bookings cover:
  - partial payment: targets are unchanged and the books tie;
  - plan change before the agreement: it follows the overflow;
  - transfer: ties;
  - agreement afterwards: nothing is outstanding, so there is no catch-up bill and the alert clears.
- Proportional bookings: `rule_raise == next_raise`, unchanged.

## Gates (`/root/kkt_qa_archive/gates_3o_2`, low parallelism)
- Q-96 **IDENTICAL**: no stored bill, receipt or ledger row changed.
- Tie-out 0 failed; old-model check EXIT 0; CI BUILD CLEAN.
- Full suite standalone: 1323 passed, 13 skipped, 1 failed (the known baseline `test_f5_project_statement_needs_project`). Peak memory 6,435 MB.
- Replica-set suite: 1325 passed, 11 skipped, 1 failed (the same known baseline). Q-96 is IDENTICAL. Peak memory 8,185 MB (cgroup limit 8 GB, close as in 3V; no OOM).

## Golden harness differences (3112c6e → 3O), every one intended
I matched rows by id with `tools/golden_explain.py`. With that matching there are **no changed money values in any of
the 302 responses**. The raw counts (21,371 diffs) come from list positions shifting, either because a field was removed
or because rows have tied sort keys.
1. **Removed: `held_until_agreement` / `held_paise` / `held_total_paise` / `held_until_agreement_paise`.**
   - Responses affected: the Agreement desk (items + total), booking agreement + schedule, Universal dues-list,
     tower-complete, customers, advances, dues top, company/finance/project runs, and the v3 customer-status column
     "Held until agreement".
   - Why: REQ-654. Under 3O nothing is ever held. All 11,174 base values were 0.
2. **Added: `account_billed_above_cap` (per desk row / agreement), `account_beyond_cap_count` (desk), `before_agreement_line` (schedule), `remark` (schedule rows / next, Customer 360 panels).**
   - Why: REQ-652/653/654. They are additive fields, and in the harness they are all false/0/None, because it has no
     P5-first booking that is not yet agreed.
3. **Order-only:**
   - demand-vs-collection, upcoming-dues, bills-vs-collection, tower-complete/inventory grids, method-analysis receipts.
   - Why: the same rows with tied sort keys. Earlier pockets showed the same pattern (3–13 lists).
4. **Projection changes from overflow:** none in this harness. Its data has no P5-first booking at ≥ the overflow point.
   They would appear only on such bookings, as Account rows of the 70 %+ stages rising by exactly the amount that used
   to be "held".

## Intended test changes (old rule → 3O)
- `test_worked_example_exact`:
  - 70 % now bills Account ₹10 L (old: ₹4 L + ₹6 L held);
  - 90 % bills ₹30 L (old: ₹4 L + ₹26 L held);
  - agreement at 90 % raises no catch-up.
- `test_random_plans_telescope`:
  - without an early agreement, `ba + bc == s × D` (old: `+ held`);
  - at 100 % without an agreement, both shares are full (old: Account stopped at Cap).
- `test_waiver_reduces_p…`: P ₹50 L at 70 % gives ₹50 L P5 + ₹13 L Account (old: ₹4 L + ₹9 L held).
- `test_random_waivers…`: before the agreement, `ba ≤ Cap or P5 fully billed` (old: `ba ≤ Cap`), and held is always 0.
- Tie-out:
  - "Account ≤ 10 % cap" became "Account above Cap only once P5 fully billed";
  - "P5 + Account + held = s × D" became "P5 + Account ≤ s × D before agreement". It uses ≤ because an old-rule booking on
    live keeps its unbilled shortfall until its next raise (REQ-656: no back-billing).

## Other
- conftest: failed-test backend logs now go to `/root/kkt_qa_archive/test_logs`. Verified: new logs appear there.
- 5S: the production runtime is recorded in `memory/qa/phase5s/production_runtime.md`: 1 worker, reload off,
  multi-document transactions.

## Retest fix (iteration_42)
- **Stale preview build.** `scripts/dev.js` rebuilt only when `build/index.html` was missing. It now also rebuilds when any
  source file (src, public, package.json, yarn.lock, .env, configs, plugins) is newer than the build. The frontend restart
  rebuilt it: served `main.00ad91f8.js` at HEAD a5ed635.
- **Gate check.** The new `tools/served_build_check.sh` builds HEAD exactly as the preview does and compares the result
  with `frontend/build` and with what :3000 serves. It printed `SERVED == FRESH`. It now runs in every
  `run_gates_3v_lowpar.sh` run (`served_build.log`), and every "ready" report must quote its last line.
- **Browser check (admin):**
  - Home strip: "Account billing beyond 10 % — agreement pending: 7".
  - BK-2627-3354: the booking banner is shown, and the remark sits on bill rows DM-2627-25590 / 25592.
  - Agreement desk: the alert is shown.
  - No "held until agreement" or "HELD NOW" text on any of them. The only src hit is a code comment.
- **Portal 404 — nothing was flipped.**
  - The portal is parked by design since Phase C (`PUBLIC_SURFACES_ENABLED=false` in backend/.env; it is an env switch,
    not a company setting).
  - It answers only requests that carry `X-Rate-Limit-Bypass: <LOGIN_RATE_LIMIT_BYPASS_TOKEN>`. The supervisor preview
    backend sets that token.
  - The 3V tester script sent the header; the 3O script (`test_tscheck_3o_remark_everywhere.py`) did not.
  - With the header, `POST /api/portal/auth/login` for 9431023456 / Buyer@12345 returns 200 now.
  - No test or purge writes this switch.

## iteration_43 fix and final gates (`/root/kkt_qa_archive/gates_3o_3`, base a5ed635)
- `/api/demands/register` rows (Payment dues → Bills raised) now carry `agreement_remark`, the stored field that every other
  screen reads. `/api/reports/upcoming-dues` rows carry `remark` (the planned overflow stage).
- The aggregate reports need nothing: bills-vs-collection / demand-vs-collection is per stage, and customer-status is per
  booking. Their drill-downs open the booking page, which already shows the remark.
- Harness: **0 differences**. The only additions are `agreement_remark` on 2,729 register rows and `remark` on 5,978
  upcoming-dues rows, plus 8 order-only lists (tied sort keys).
- SERVED == FRESH (HEAD 926d353, main.00ad91f8.js). Q-96 IDENTICAL on both suites. Tie-out 0 failed; CI build clean.
- Standalone: 1322 passed, 14 skipped, 2 failed. Replica-set: 1325 passed, 10 skipped, 3 failed.
  - Known baseline: `test_f5_project_statement_needs_project`.
  - `test_story_chronology_zero_problems`: it reads the preview DB, which still holds the tester's tscheck-3o/3p bookings
    BK-2627-3345…3359 (booked 25 Nov, lead dated 26 Nov). The purge is held until root's retest. All of them are tscheck.
  - Replica only: `test_portal_schedule_carries_the_remark`, my in-process test. The Motor client was bound to another
    test's event loop. I fixed the test to use its own client and re-ran it with -n 2 next to the loop-using tests:
    26 passed.
