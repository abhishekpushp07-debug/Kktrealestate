# Phase BKA3c (MASTER_PLAN P10): booking create on the owner-app API (the most sensitive pocket)

- Phase version: phase-bka3c. Builder: web_app_dev, branch `bka3c` from phase-bka3b. Backend only.
- Read first:
  - phaseBKA/discovery.md (Wizard + Create rules);
  - contract_design.md (D1 reuse, D3 writer lane + the PIN stamp, D5 errors);
  - the BKA3a/3b reports (the writer lane, the idempotency table, `Unstored`, `after.via`);
  - FORK_GUIDE "P5 visibility" (WP5 ruling B).
- Rule: **no new money logic.** The website's `POST /bookings` handler (bookings.py:312) is called in-process, untouched, with the website's BookingIn body model. If it can't be called without an edit, stop and report it as its own refactor pocket, with byte-equal A/B proof.

## Decisions
- **Price parity (WP5 ruling B):** `POST /sales/flats/{id}/price` (from bka1b) is aligned to the website: a person with the booking right sees and enters the P5/Account split exactly as the website wizard does. Present mode stays P5-free, always. The bka1b difference is retired here and documented.
- **Writes (writer lane, Idempotency-Key required):**
  - `POST /sales/bookings` → the website's create handler. Everything else comes through unchanged:
    - BookingIn: flat, customer, co-applicants, plan, price/discount + reason, cash_in_agreement, parking, broker_name, sales_user_id, lead_id, booking_date ≤ today, remarks;
    - the rights: `sales.booking.create` + `ensure_project_access`;
    - the flat-state rules (FLAT_NOT_AVAILABLE / FLAT_HELD_BY_OTHER / FLAT_NOT_SALEABLE);
    - PRICE_REQUIRED / COST_NOT_SET / PLAN_NOT_APPLICABLE, the discount reason, and the P5 split rules;
    - the atomic flat claim (409 "was just taken");
    - `@transactional` + compensators;
    - gap-free booking numbers;
    - the ledger/demands rebuild;
    - `after_commit` documents (allotment, cost sheet, schedule);
    - audit + lead stage history + `after.via = "owner_app"`.
  - Parking attach/detach before create: wrap the website's `/parking/{slot}/attach|detach` with its own rights.
- **The PIN stamp (D3, approved earlier):**
  - a successful `/unlock` stamps `pin_ok_at` on the link;
  - `POST /sales/bookings` needs a stamp ≤ 120 s old and uses it up (one stamp, one booking attempt that reaches the handler);
  - otherwise 401 PIN_REQUIRED, nothing written, not stored.
  - A replay of a stored success with the same key returns it without needing a new stamp.
- **Idempotency** as in BKA3a: store 2xx + deterministic business 4xx. Never store 401/403/409 (incl. "just taken", LOCKED, IN_PROGRESS)/429/5xx. A concurrent duplicate gets the first answer.
- **Lock or panic mid-create:** all or nothing (the website's transaction). The lab kills the lock in between the claim and the commit.
- **Reads** for the wizard:
  - `GET /sales/settings/bookings` (the website's /settings/bookings, the fields the wizard uses);
  - `GET /sales/parking?project=` (the website's list);
  - `GET /sales/sales-users` (the website's list the wizard uses).

## Requirements
- REQ-1512 [event] When a linked person with the booking right and a fresh PIN stamp creates a booking with a new key, the server shall create it exactly as the website would.
- REQ-1513 [unwanted] If the PIN stamp is missing or older than 120 s, then the server shall answer 401 PIN_REQUIRED and write nothing.
- REQ-1514 [event] When two creates for the same flat arrive at the same moment (app/app or app/website), exactly one booking shall exist.
- REQ-1515 [unwanted] If the same key is sent again, then the server shall return the first answer and create nothing.
- REQ-1516 [state] While the company is locked, the create shall answer 409 and write nothing; a lock during the create leaves no partial booking.
- REQ-1517 [always] The booking's ledger, demands, documents, numbers and audit shall equal those of a website booking with the same inputs.
- REQ-1518 [event] When a person with the booking right asks the price, the server shall show the P5/Account split as the website wizard does.

## Quality
```
Q-1468  Tag: Trust.SameAsWebsite
        Scale: differences between app and website bookings (booking doc, flat, ledger, demands, plan timeline, documents registered, numbers, audit/History, notifications, lead stage)
        Meter: lab twins on one copy, 40 varied inputs (plans, discounts + reason, cash_in_agreement splits, co-applicants, parking, broker, lead conversion, a held-for-customer flat, booking dates)
        Must: 0
        Plan: 0
Q-1469  Tag: Safety.DoubleBooking
        Scale: flats with more than one active booking
        Meter: lab, 100 races (phone/phone, phone/website), plus 200 replays
        Must: 0
        Plan: 0
Q-1470  Tag: Numbers.GapFree
        Scale: gaps in booking/document numbers after mixed creates with failures, races and mid-create locks
        Meter: the BK3 gap check
        Must: 0
        Plan: 0
Q-1471  Tag: Money.FIN
        Scale: FIN/Universal report differences between a copy with app-made bookings and one with the same bookings made on the website
        Meter: the FIN golden + the Universal tie-out
        Must: 0
        Plan: 0
Q-1472  Tag: Speed.Website
        Scale: website p95 change while 10 phones run the wizard (≤ 1 % creates) + browse
        Meter: the Q-252 method with the website control at the same mix; app ≤ control + 5 points
        Must: ≤ 15 %
        Plan: ≤ 10 %
```
