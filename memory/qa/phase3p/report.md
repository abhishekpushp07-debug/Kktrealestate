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
