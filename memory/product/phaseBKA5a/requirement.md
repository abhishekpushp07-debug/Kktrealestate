# Phase BKA5a (MASTER_PLAN P12): payments on the owner-app API

- Phase version: phase-bka5a. Builder: web_app_dev. Branch `bka5a` from phase-bka3d, in its own worktree. Backend only.
- Read first:
  - phaseBKA/discovery.md ("Post-booking → Payments");
  - contract_design.md (D1 reuse, D3 writer lane + PIN stamp, D5 errors);
  - the BKA3a/3c reports (the writer lane, owner-app idempotency, the PIN stamp, `after.via`);
  - the LANE1 report;
  - FORK_GUIDE "P5 visibility" (WP5 ruling B).
- Rule: **no new money logic.** The website handlers in routers/payments.py are called in-process, untouched, with their own body models:
  - `POST /payments/allocation-preview`
  - `POST /payments`
  - `GET /payments`, `/payments/{id}`, `/payments/demands`, `/payments/summary`, `/payments/cheques-in-hand`
  - `POST /payments/{id}/clear|bounce|reverse`
  If a handler can't be called without an edit, stop and report it as its own refactor pocket.

## Decisions
- **Routes** under `/api/owner-app/v1/sales/payments...`, one thin wrapper per website route above. Each re-runs that route's own require() (`finance.payment.create`, and the website's rights for view, clear, bounce and reverse) and `ensure_project_access`.
- **Everything passes through unchanged:**
  - the mode decides the share (CASH = the P5 share, else Account); `P5_NOT_FOR_ACCOUNT` and `SHARE_MISMATCH`;
  - GST/other charges are Account only;
  - non-cash modes need a bank account + a reference;
  - payment_date ≥ booking_date;
  - clear-immediately vs pending;
  - the booking_lock single writer;
  - gap-free receipt numbers (doc_series);
  - the allocation;
  - audit + `after.via = "owner_app"`.
- **P5 (WP5 ruling B):** a person sees and uses CASH/P5 on a payment exactly as the website allows that person. A non-P5 person is refused or hidden exactly as the website does. No extra rule.
- **Masters read only:** payment modes and bank accounts come from the website's /master lists (read wrappers). Nothing is edited from the app.
- **Writes = writer lane:**
  - Idempotency-Key required (owner-app idempotency, company + link + key);
  - store 2xx + deterministic business 4xx; never store 401/403/409/429/5xx;
  - **PIN stamp (D3) required** for `POST /payments` and for clear/bounce/reverse: ≤ 120 s, one stamp per attempt that reaches the handler;
  - a replay of a stored success returns it without a new stamp.
- **Lock or panic mid-payment:** all or nothing (the website's transaction).
- No cache.

## Requirements
- REQ-1550 [event] When a linked person with `finance.payment.create` and a fresh PIN stamp records a payment with a new key, the server shall record it exactly as the website would (receipt, allocation, ledger, audit via owner_app).
- REQ-1551 [unwanted] If the PIN stamp is missing or older than 120 s, then the server shall answer 401 PIN_REQUIRED and write nothing.
- REQ-1552 [unwanted] If the same key is sent again, then the server shall return the first answer and record nothing new.
- REQ-1553 [unwanted] If the payment breaks a website rule (share, bank/reference, date, P5 right), then the server shall return the website's exact error and write nothing.
- REQ-1554 [event] When two phones pay the same booking at the same moment, the server shall record both or refuse one exactly as the website's booking_lock does, with no double allocation.
- REQ-1555 [state] While the company is locked, every payment write shall answer 409 and write nothing.
- REQ-1556 [unwanted] If a lock lands during a payment, then the server shall leave either the whole payment or none.
- REQ-1557 [event] When a person with the website's right clears, bounces or reverses a cheque with a fresh stamp, the server shall do exactly what the website does.
- REQ-1558 [event] When a linked person opens the payment lists, the detail, the allocation preview, the demands, the summary or cheques-in-hand, the server shall return exactly the website's answer for that person.

## Quality
```
Q-1500  Tag: Trust.SameAsWebsite
        Scale: differences app vs website payments (receipt, number, allocation, ledger, booking dues, audit/History, notifications)
        Meter: lab twins on one copy, 40 varied payments (cash/P5, cheque pending→clear, bounce, reverse, NEFT/UPI with bank+ref, part payments, GST/other charges, over-allocation)
        Must: 0
        Plan: 0
Q-1501  Tag: Money.DoubleAllocation
        Scale: payments or allocations recorded twice
        Meter: lab, 100 races (phone/phone, phone/website, same booking) + 200 replays
        Must: 0
        Plan: 0
Q-1502  Tag: Numbers.GapFree
        Scale: gaps in receipt numbers after mixed payments, failures, races and mid-payment locks
        Meter: the BK3 gap check
        Must: 0
        Plan: 0
Q-1503  Tag: Money.FIN
        Scale: FIN/Universal differences between a copy with app payments and one with the same payments on the website
        Meter: the FIN golden + the Universal tie-out (41 laws)
        Must: 0
        Plan: 0
Q-1504  Tag: Exposure.P5
        Scale: P5/cash data shown to a person the website would not show it to
        Meter: the P5 scan over every new route for Owner, Accounts, Sales (no P5 right) and a one-project person
        Must: 0
        Plan: 0
Q-1505  Tag: Speed.Website
        Scale: website p95 change while 10 phones use payments (≤ 1 % writes) + browse
        Meter: the Q-252 method, website-only control at the same mix, 3 trials; report the control's spread
        Must: ≤ 15 %
        Plan: ≤ 10 %
```
