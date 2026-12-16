# Phase BKA3b (MASTER_PLAN P09): flat holds on the owner-app API

- Phase version: phase-bka3b. Builder: web_app_dev, branch `bka3b` from phase-bka3a (it reuses the writer lane + the idempotency store). Backend only.
- Read first: phaseBKA/discovery.md (Holds), contract_design.md (D1, D3, D5), and the BKA3a report (the writer lane, the idempotency table, `after.via`).
- Why: in Present mode or the wizard, the owner holds a flat for a customer while they decide. The website rules apply unchanged.

## Decisions
- Write routes (writer lane, Idempotency-Key required; the store table as in BKA3a):
  - `POST /sales/flats/{id}/hold` → the website's `POST /inventory/status` handler with the hold action and the website's StatusIn body (reason from the hold-reason master, for-customer, note, expiry as the website allows). Rights `inventory.hold.create`.
  - `POST /sales/flats/{id}/release` → the same handler, release action. Rights `inventory.hold.release`, or the hold is the person's own, exactly as the website decides.
  - `POST /sales/flats/{id}/undo` → the website's undo route, only if the website offers it for that change and that person.
- Read routes (reader lane): `GET /sales/hold-reasons` (the master, read-only) and `GET /sales/flats/{id}/hold`, i.e. the current hold as the website shows it to this person (masked for people without `inventory.real_status.view`, the same as the card).
- Website rules pass through unchanged (corrected 14 Dec after reading the code):
  - The route answers 200 with per-flat `skipped[{code, reason}]` (NO_CHANGE, NOT_YOUR_HOLD, LOCKED, NOT_MANUAL, VERSION, PERMISSION).
  - The app maps a skipped single flat to 409 + the website's skip code (403 for PERMISSION). It never stores these.
  - Already held by the same person for the same customer → 200 with the current hold.
  - The override right is `inventory.hold.release_any`.
  - Expiry is handled by the website's sweep (not touched).
  - Notifications and History rows as the website writes them, plus `after.via = "owner_app"`.
- Concurrency: two phones, or a phone and the website, holding the same flat at the same moment → exactly one wins, and the other gets the website's refusal.
- The grid/card/present reads show the hold immediately (the data stamp moves; BKA1b's per-block cache does not hold flat status).
- Present mode never shows hold detail (unchanged).

## Requirements
- REQ-1506 [event] When a linked person holds an available flat with a new key, the server shall hold it exactly as the website would.
- REQ-1507 [unwanted] If another person already holds the flat, then the server shall refuse with the website's FLAT_HELD_BY_OTHER and change nothing.
- REQ-1508 [event] When two holds for the same flat arrive at the same moment, the server shall let exactly one succeed.
- REQ-1509 [event] When a hold is released by its holder or a person with sales.hold.release, the flat shall return to its previous status as on the website.
- REQ-1510 [unwanted] If the person lacks the hold right, then the server shall refuse with the website's error and write nothing.
- REQ-1511 [state] While the company is locked, hold and release shall answer 409 and write nothing.

## Quality
```
Q-1465  Tag: Trust.SameAsWebsite
        Scale: differences between app holds and website holds (flat status, hold record, History, notifications, audit) for the same inputs
        Meter: lab twins on one copy, 40 holds/releases/undos incl. expiry and override cases
        Must: 0
        Plan: 0
Q-1466  Tag: Safety.Race
        Scale: flats held by two people at once
        Meter: lab, 100 races (phone vs phone, phone vs website)
        Must: 0
        Plan: 0
Q-1467  Tag: Speed.Website
        Scale: website p95 change while 10 phones hold/release at a realistic mix (≤ 2 % writes) + browse
        Meter: the Q-252 method with the website-only control at the same mix; app ≤ control + 5 points
        Must: ≤ 15 %
        Plan: ≤ 10 %
```
