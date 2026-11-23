# Safe pause for publish: 2026-11-23 (tag `deploy-2026-11-23`)

## HEAD deployed
- `main` at `06ee6a6`: the 3A fix pocket on top of 3A.
- The tag points at the commit that adds this file. That commit contains only this note.

## What's in it
- **Phase 3A, complete:** P5-first billing rule, Agreement gate / Desk / Home card, ₹0-stage markers, agreement kept across plan change, revision and transfer, and the P5-first GST rewind on plan change.
- **3A fix pocket (iteration_33):**
  - Amber "Home loan before agreement" on the payment form. It is also returned by `_headroom_warnings` and allocation-preview. It is a warning only and appears only on p5_first bookings that are not yet signed.
  - Spec wording for the "Account above 10 % before agreement — allowed, noted" line.
  - Spec wording for the Sales disabled reason, plus an Owner override hint.
- **Preview data only, made through audited paths (no code):**
  - 3ADEMO / 3ADEMO50 / 3ADEMO90 are assigned on Towers A, B and C through `POST /payment-plan-assignments`. They were run once with `tools/seed_3a_demo.py --plans-on-all-towers`.
  - Tester residue purged with `tools/purge_tester.py`: 16 bookings (BK-2627-3294…3310), 20 customers and 94 bills. Their numbers are in number_skips. BK-2627-3296, consumed by a failed tester create, is registered as a skip. Flats went back to Available with their cost intact.
  - Demo bookings kept: 3284 / 3285 / 3286 / 3288 / 3290 / 3293.
- **What could create demo data on production:** nothing in start-up or migration code creates demo plans or bookings.
  - `seed_3a_demo.py` runs only from the nightly demo refresh, behind `guard()`: `DEMO_AUTO_REFRESH=true` AND every served host is a demo host. billpe.com is excluded.
  - The only 3A start-up step is the one-time `billing_rule: "proportional"` tag on untagged bookings.

## Gates on this HEAD
- **3A targeted tests and guards:** 3A + D1/D4/D5/D6 guards (agreement_3a, billing_rule_3a, demo_refresh, cors_matcher / deny, 3sb, 3sb_review, 3s_storage, round3): **103 passed**.
- **Preview data:** tie-out 0 failed. Doc-series audit `broken: []` (invoice/2627 26, p5/2627 29, both consecutive). Story check 0 problems.
- **Older-DB checks:**
  - `oldmodel_copy_check`: **8/8**.
  - Billing-rule tag on a copy with 82 untagged bookings: 82 tagged `proportional`. A rerun changed nothing. The 6 p5_first bookings were untouched, with one audit row.
- **Build:** `yarn build` passes; the served bundle is `main.674c7005.js`, the same as the build, with no 3R code.
- **Deployment agent:** PASS, no blockers.
- **Full suite:** not rerun at this pause (instructed). The last run was at `d2c295e`: 1230 passed, with 1 known flaky test (`test_bills_vs_collection_default_equals_customer_status`).

## Not in it
- **Phase 3R (Royal finish):** none of it is deployed. It lives on branch `wip/3r` (commit on top of `06ee6a6`).

## Resume 3R
1. `git checkout wip/3r` (or `git merge wip/3r` into main).
2. **Done so far:**
   - `frontend/src/styles/royal.css`: GlassCard `.r-glass`, GlossTab `.r-gloss`, RunBorder `.r-run`; the ray sweep at 115° with ≤ 3 at once; the five-colour running border via `@property --r-angle`; pause, reduced-motion and no-backdrop-filter fallbacks.
   - `frontend/src/components/royal/index.jsx`: `useRoyal` hook (visibility + IntersectionObserver pause) and the wrappers.
   - It is not yet wired into any page.
3. **Next:**
   - Add `r-royal r-royal-bg` + `ref={useRoyal()}` to the roots of ReportsV3 (`reports-hub`), ReportSheet and Universal (`universal-page`).
   - Add `r-royal` to the mobile rail portal `<div className="u-wrap">`.
   - Add `r-glass r-glass-dialog` to the Drill `DialogContent`.
   - Then the PDF and Excel print equivalent in `reports_universal/book.py` / `viz.py`:
     - KpiCard top-light gradient + hairline highlight;
     - page wash in `_hf`;
     - a zero-height five-colour hairline flowable after each H1;
     - Excel header gradient fill + tab colours.
4. **Evidence:** PNG + webm in `memory/qa/phase3r/visual/`, the Q-91 Chrome trace, the Q-92 contrast numbers, and the Q-93 R1 checks + tie-out. Then the full suite, the build and the served bundle.

## Open items
- `test_bills_vs_collection_default_equals_customer_status` flakes under load: two reports are read a moment apart while another worker raises a bill. It passes alone.
- Lint: the `user` variable in `PostPayment.jsx` (line 160) is unused. The warning predates this work and isn't a blocker.
