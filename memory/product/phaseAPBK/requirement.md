# Phase AP-BK (MASTER_PLAN P22 + P23 + P24): the booking wizard in the app

- Phase version: phase-apbk. Builder: e1_expo_frontend_dev. /app/mobile only. On main (R12, where the BKA3a/3b/3c routes are live).
- Read first:
  - MASTER_PLAN P22, P23 and P24 (the item lists; build all of them, except where a decision below says otherwise);
  - phaseBKA3a, phaseBKA3c and phaseBKA1 (P07 price) requirement/journeys, plus their reports under memory/qa/;
  - phaseAPW1 (the write client, PIN sheet and file open);
  - phaseAPPR (the flat card's "Book this flat" now opens this wizard);
  - phaseAPUI5 (the look).
- No server change. The website's booking wizard (/app/frontend) is the reference for fields, order, wording of rules and validation. Read it, never edit it.

## Decisions
- **3 steps, like the website:** Who (customer) → Price & Plan → Confirm.
  - The draft lives in memory only. It is wiped on lock, unlink, app background > 5 min, or leaving the wizard.
  - Back and forward keep the entered data.
- **Who:**
  - search plus the duplicate check while typing (the check-duplicate route);
  - the new-customer form with the website's fields;
  - co-applicants (new or existing);
  - KYC: camera/gallery upload through the BKA3a upload routes, with progress and retry; the camera only when the user taps;
  - lead link if opened from a lead;
  - the whole step is hidden without `sales.customer.create` (the server decides; the app follows /me rights).
- **Price & Plan:**
  - the price card from the price route (P5/cash fields only if the server returns them to this person; identical gating);
  - agreed price, with a discount reason when it is below list;
  - the plan picker and schedule preview;
  - parking attach/detach (the BKA3c parking routes);
  - other charges (view);
  - the live breakdown preview (breakdown-preview, debounced ≥ 400 ms, one request in flight);
  - broker and sales person (sales-users);
  - the booking date (≤ today) with the existing wheel picker;
  - remarks.
  - Money is handled in paise and never as floats.
- **Confirm:**
  - a summary, then the PIN re-ask (a fresh stamp), then create with ONE Idempotency-Key per confirm;
  - in-flight pulse dots, no double submit;
  - success shows "Booked ✓" with the booking number, plus "Open allotment PDF" through the documents routes and the AP-W1 file open;
  - 409 "just taken" → a friendly message and back to the grid; `FLAT_HELD_BY_OTHER` → its message;
  - a network loss mid-create → "Checking…", then a retry with the same key that gives the true result;
  - a lock mid-create → curtain and wipe (the server is all or nothing).
  - Booking detail is P25; until then the success screen only offers the allotment PDF and "Done".

## Test data rules (preview KKT, which is dev data, not production)
- At most **2** real bookings and 2 new customers, named `ZZ App Test <n>`, on Available flats. Record the flats, customers and booking numbers in /app/mobile/qa/apbk/test_data.md.
- No edits to masters, prices or other bookings. KYC test images must be generated dummies, never real documents.
- Every other check (refusals, 409, PIN expiry, network loss) must use the 422-invalid-body method or the website's refusals, so it writes nothing.
- After the proof, the orchestrator asks web_app_dev to cancel the 2 test bookings through the website's own cancel route.

## Requirements
- REQ-1660 [event] When the user completes the 3 steps and confirms with the PIN, the app shall create one booking through the server and show its number.
- REQ-1661 [unwanted] If the user taps confirm twice or the network drops, then the app shall create at most one booking (the same key).
- REQ-1662 [unwanted] If the flat was just taken or is held by someone else, then the app shall say so plainly and return to the grid.
- REQ-1663 [state] While the person has no P5 right, the wizard shall show no P5/cash field or figure.
- REQ-1664 [event] When the inputs change, the breakdown preview shall equal the server's breakdown for the same inputs.

## Quality
```
Q-1610  Tag: Trust.Preview
        Scale: differences between the app's breakdown on screen and the server's breakdown-preview for the same inputs
        Meter: 30 input sets (plans, discounts, parking, charges, P5 0/non-0 for a P5 person)
        Must: 0
        Plan: 0
Q-1611  Tag: Money.NoDouble
        Scale: bookings created twice
        Meter: double-tap + forced network drop after send, via the 422-invalid method for repeats, and the 2 real bookings
        Must: 0
        Plan: 0
Q-1612  Tag: Privacy.P5
        Scale: P5/cash text on wizard screens for a non-P5 person
        Meter: a screen-text scan (Sales person without P5)
        Must: 0
        Plan: 0
Q-1613  Tag: Trust.Booking
        Scale: differences between the 2 app bookings and the website's view of them (ledger, demands, documents, History "via owner_app")
        Meter: website API reads after creation
        Must: 0
        Plan: 0
Q-1614  Tag: Speed.Motion
        Scale: dropped frames across step changes and the live preview (web meter)
        Meter: 3 runs
        Must: ≤ 8 %
        Plan: ≤ 5 %
```
