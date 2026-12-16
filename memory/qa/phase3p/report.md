# Phase 3P: Priority fixes. Report

Tag: `phase-3p` (the final 3P commit). Base: `6fc61d3` (first-launch reset kept intact). 3R is still parked on `wip/3r`.

## Commits
- `74e2f11` 3P-A: master lists refresh at once.
- `b68506d` 3P-E: customer create and edit in one request.
- `8a53ca9` 3P-F: the booking always reaches the price step (inline "Set this flat's price").
- `8ca5973` 3P-D: Olive example + stage complete → P5-first dues chain test.
- `accc403` 3P-B/C: tower stage plan + tower payment plans; one-plan-one-tower guard.
- `ea6665b` OpenAPI snapshot + permission matrix: `/tower-payment-plans`.
- `ca0dec0` format.
- `df52013` Fixes from testing (iteration_57):
  - consent email/sms accepted;
  - installments carry the stage name;
  - pincode checked before send;
  - the wizard hides the price of an unpriced flat;
  - the Construction screen uses the same stage plan label;
  - template "on booking" becomes a 0-day row.
- `7c32640` purge_tester also removes tester-named payment plans and flat types.
- `ecb314c` Gates:
  - error codes registered;
  - the demo marker keeps a full timestamp;
  - disabled buttons say why;
  - test fixes (the 3P chain runs on its own tower, the consent test uses the suite server).

## Data safety (Q-96)
- `tools/checksum_3p.py` hashes bookings, demands, receipts, ledger entries and the payment plans used by bookings, excluding tscheck records. The baseline is `q96_before.json`.
- After all pockets, the purge and testing: **IDENTICAL** (88 bookings, 709 demands, 3031 ledger entries, 7 plans).
- The baseline was taken after the code-only pockets A/E/F/D. None of them writes booking data.
- The tester's records (3 customers, 2 SGH payment plans + 2 assignments, 1 flat type, 1 amenity) were purged with audit rows. Their customer numbers were registered as skips.
- CUST-2627-7942 was removed with an audit row. CUST-2627-7941 and 7943 were kept.
- Note: at 14:18–14:19 UTC an external browser session (IP 103.155.3.95, admin@kkt.in) marked SGH Tower C's last 3 stages complete on the preview. That raised 96 ON_STAGE bills. This was not the suite (127.0.0.1 → kkt_test) and not the testing agent.

## Gates (final tree `ecb314c` + docs)
- **Full suite, standalone (`full_sa2.log`):** 1247 passed, 12 skipped, 2 failed.
  - `test_f5_project_statement_needs_project` is a known pre-existing failure (its fixture picks a project with no rows).
  - `test_phase_r1::test_book_build_writes_no_file_storage` is flaky: it counts `storage_ledger` while other xdist workers write to it. It passes alone and passed in the first standalone run and in replica-set mode.
- **Full suite, replica set, KKT_TXN_STRICT=1 (`full_rs.log`):** 1248 passed, 11 skipped, 2 failed.
  - `test_f5`: pre-existing, as above.
  - `test_phase3sb::test_real_project_waits_for_smoke` is a timing-sensitive migration-lease test. It passes alone and passed in standalone.
- **The first standalone run (`full_sa.log`)** found 7 more failures, all fixed in `ecb314c`. 3 came from the first-launch pocket (error codes not registered, the demo marker date, a disabled button with no reason). 4 came from 3P (OpenAPI snapshot, the bundle max-age test, the inline password in the tester's test, d_perf on the preview's now-complete Tower C).
- **Tie-out on a copy of test_database:** 0 failed (`tieout.log`, `tieout2.log`). Old-model checks: 8/8 (`oldmodel.log`).
- **Build:** `yarn build` passes; the served bundle `main.0485c656.js` = build.
- **Deployment agent:** PASS.
- **Browser:**
  - testing agent iteration_57: all journeys pass after the consent fix;
  - own smoke: Payment Plans two-tower form shows "<Tower>: 90 % — add 10 %" with Save disabled.

## Fix round 1 (root: tester iteration_34; our retest: iteration_58)
- `79fc547` **HIGH-1:**
  - stage plan edits send `version` (Masters → Stage Plans and Project → Plans tab);
  - a stale edit gets 409 VERSION_CONFLICT "Changed by someone else — reload".
- `3667e05` Edit keeps the plan's internal name. The default "<Tower> stage plan" label is not stored, and `display_name: ""` clears it, so a rename can be fully undone.
- `59002d4` **HIGH-2:**
  - the Idempotency-Key is tied to the request body: the same body reuses its key (double press or retry), a changed body or any 4xx gets a new key;
  - IDEMPOTENCY_MISMATCH is never shown raw;
  - field errors clear on edit.
- `110d09b` The form has `noValidate`, so the app's own plain email and pincode messages appear inline under the field.
- `06ad039` Server pattern errors are plain words: "Enter a valid email, like name@example.com", "Pincode must be 6 digits".
- `53b0adf` **REQ-556:** the "List may be out of date — Refresh" line appears at the top of the page when a list refresh fails.
- `b92e2d4` One catalogue revalidate per 30 s window (shared in-flight request). The tester saw 21 parallel requests before this.
- `8e228fd` **REQ-588:** a stage-raised bill has the same amounts on the ERP schedule (Payment dues), the portal schedule and the bill itself (asserted).
- `84b172d` purge_tester also removes tester-named towers with no bookings.
  - Purged from the preview: 32 tscheck towers (47 flats, 23 stage plans), 17 tscheck plans, 20 flat types, 15 customers, 4 bookings (with their 14 bills and 18 ledger rows).
  - These were made 16:52–17:01 by the independent tester, plus 2 customers from iteration_58.
  - Q-96 still IDENTICAL.
- **Gates:**
  - Full suite standalone (`full_sa3.log`): 1247 passed, 13 skipped, 2 failed.
    - `test_f5`: pre-existing.
    - `effects/test_events.py::test_transfer_effects` is order-dependent: it needs `test_payment_post_effects` to run first in the same worker. It passes when the module is run on its own (17/17) and passed in every earlier full run.
  - Targeted run after the last commits: 37 passed (customers, 3P, idempotency, stage plans, masters, templates, format, browser controls, OpenAPI, permission matrix).
  - Tie-out 0 failed (`tieout3.log`). Old-model 8/8 (`oldmodel3.log`).
  - Build: served `main.9ac35019.js` = build.

## Fix round 2
- `201dc7c` **REQ-556:**
  - a failed list load now notifies every listener, so the stale line shows even when no list is loaded yet;
  - a page reload keeps this user's saved lists (owner id checked when read), so dropdowns stay filled when the refresh fails.
  - Root cause: `switchSession` cleared the catalogue copy in IndexedDB on every reload.
- `a0a059e` A Booked, Sold or Blocked flat from `?flat=` is never preselected. The form shows "This flat is already booked — pick another flat". `?customer_id=` preselect works (verified).
- `HEAD` The warning clears once a flat is picked, and the summary totals hide while no flat is chosen.
- **Gates:**
  - targeted tests: 23 passed;
  - build: served `main.b22789fe.js` = build;
  - testing agent iteration_59: both checks PASS. 3p-catalogue-stale-line passed both ways. In 3p-book-price-inline-stage-dues, the disabled reason is visible; every SGH flat already has a price, so the inline price panel itself could not be re-tried. The chain itself is covered by `test_stage_dues_3p` and passed in the root tester's rerun.
- **Purge:** 5 more tscheck towers, plans and flat types left by the root tester. Q-96 IDENTICAL.

## Fix round 3
- `09530a8` The stage picker loads every stage: `getAll` in lib/api.js pages past the 200-row cap. An order row whose stage is unknown shows "(missing stage)" and can still be removed.
- `2e73de9` purge_tester now also removes tester-named construction stages that no tower, plan, template, payment plan, booking or bill uses, and tester-named plan templates. Every removal is audited.
  - Purged from the preview: 192 tscheck stages, 2 tscheck payment plan templates, plus 6 towers, 5 plans and 5 flat types left by the tester.
  - The 18 real stages remain, including the owner's "BRICK WORK".
- **Other master pickers:** QuickCreate and QuickCreateSelect also use `page_size=200`. They only fetch the newest rows (`sort=-created_at`) to find a just-created record, so the cap doesn't affect them. Left unchanged.
- **Gates:**
  - targeted tests: 24 passed;
  - build: served `main.4013f93b.js` = build;
  - iteration_60: 3p-tower-stage-plan rerun 4/4 PASS. The picker lists all 18 stages with no blank rows. A stage was added, saved and reverted. The guard messages still show. The "(missing stage)" row could be removed. Each page sends one `page=1&page_size=200` call.
- Q-96 IDENTICAL.
