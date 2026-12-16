# PAY2 (release 12.0.2): the payment date rule applies to auto allocation too

Branch `pay2` from main, backend only.

## Change
`routers/payments.py` `PaymentIn._rules`: the website's existing future-date rule ("payment_date cannot be in the future", 422 VALIDATION_ERROR, the same pydantic validator and message) now runs **before** the auto-allocation early return. It applies to every allocation mode, for both the website and the owner-app wrapper, which validates with the same `PaymentIn`.
- The booking-date rule ("payment_date cannot be before booking_date", in the handler) already ran for every mode and is unchanged.
- No new rule.
- **One-path-only rule listed for root, not changed:** `other_charge_line_id is required for other-charge payments` (`against = OTHER_CHARGE`) is still checked only for manual allocation. Auto allocation ignores `against`. A test pins the current behaviour.

## Q-1640 Money.DateRule: **PASS** (fresh copy, `tools/lab/pay2_lab.py`)
- AFTER: 20 tries per mode per surface (website `POST /api/payments` and owner-app `POST /owner-app/v1/sales/payments`, auto and manual). Each set of 20 was 10 future-dated (half tomorrow, half 2099-01-01) and 10 dated before the booking.
  - **80 of 80 refused with 422**, and **0 payments written**.
  - Future dates got "payment_date cannot be in the future" and dates before the booking got "payment_date cannot be before booking_date", the same message on every path.
- BEFORE (main, evidence of the bug): a future date was **accepted (201) with auto allocation, on the website and on the app (2 of 2 each)**, and refused with manual.

## Q-1641 Trust.Unchanged: **PASS** (two identical copies; W = BEFORE tree, A = AFTER tree; the BKA5a payment scenarios on both)
- 17 payments made (201) plus the same 409 refusals.
- Receipts, allocations, ledger, demand schedules and Universal: **0 differences**.
- FIN golden, 396 responses, BKA5a `fin` method (new payment ids written as their receipt numbers): **0 differences**.
- Laws 41/41 on both copies.

## Measure only
- **Future-dated payments, preview:** of 1,662 payments, **1** has a payment_date after today: KKT/9899/00001, 2099-01-01, now Bounced, the AP-PY evidence on BK-2627-3377.
  - 6 more have payment_date one day after their created_at date, but all were created after 18:30 UTC, so they're the same day in India (IST), not future.
  - Lab copies are taken from the preview DB, so a live-like copy shows the same 1. The off-box archive (2026-11-24) predates the AP-PY pocket.
- **"The user list answered 0 per role": tool misuse, not a website bug.** `GET /api/users` gives each user one `role_id` and `role_name`, and my count read a non-existent `role_ids`. With paging, KKT has 93 users. "Sales" has 3, the most of any Sales-type role, and it's the role the ZZ fixture copies.

## Gate
- Targeted: `tests/test_pay2_date_rule.py` (5) + `test_bka5a_payments.py` → 22 passed.
- Full suite on 8bba2f2 (4 shards × 1 worker, private mongod): **461 passed · 607 passed · 495 passed · 483 passed, 0 failed**.
- Release commit: VERSION 12.0.2 + release notes; merged onto main with `--no-ff` (mobile commits kept), merge_check, tag `phase-release-12.0.2`, backup + restore-check.
