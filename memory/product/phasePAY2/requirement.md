# Phase PAY2: the payment date rule applies to auto allocation too (release 12.0.2)

- Phase version: phase-pay2 → main as 12.0.2 through a gated merge. Builder: web_app_dev. Branch `pay2` from main. Backend only.
- Why: the AP-PY app pocket proved that `POST /api/payments` with auto allocation accepted a payment dated 2099-01-01. The future-date check (and maybe the other date checks) only runs on the manual-allocation path. The owner-app wrapper calls the same handler, so both website and app are open. Evidence: cheque KKT/9899/00001 on BK-2627-3377 (preview, since bounced).
- Change: in the website's payment handler, run the date rules the website already defines (payment_date ≤ today in the business time zone; payment_date ≥ booking_date) for EVERY allocation mode, at the same place and with the same error code and message the manual path uses today. No new rule. If the code shows another rule that also runs only on one path, list it and ask before changing it.
- Measure only: how many existing payments (preview, and a live-like copy) have a payment_date after their created_at date or after today. Report the count; do not change data.
- Also, measure only: the role user list answered 0 for every role in the fixture tool. Is that a website bug or a tool misuse? Say which.

## Requirements
- REQ-1690 [unwanted] If a payment's date is after today or before the booking date, then the server shall refuse it with the website's existing date error, whatever the allocation mode.
- REQ-1691 [event] When a valid payment is recorded in any mode, the server shall behave exactly as before PAY2.

## Quality
```
Q-1640  Tag: Money.DateRule
        Scale: payments accepted with a future date or a date before the booking, auto + manual, website + owner-app
        Meter: lab, 20 tries per mode/surface
        Must: 0
        Plan: 0
Q-1641  Tag: Trust.Unchanged
        Scale: differences for valid payments before vs after (receipt, allocation, ledger, audit)
        Meter: the BKA5a twins (20) on two identical copies
        Must: 0
        Plan: 0
```
- Gate for 12.0.2: targeted tests, one full suite, a merge onto main that keeps the mobile commits, merge_check FRONTEND == HEAD, the tag, a backup plus a restore-check.
