# Phase AP-BL (MASTER_PLAN P25): bookings list + detail in the app

- Phase version: phase-apbl. Builder: e1_expo_frontend_dev. /app/mobile only. On main (R12: the BKA3d routes; documents BKA5b).
- Read first:
  - MASTER_PLAN P25 (the item list);
  - phaseBKA3d requirement/journeys + its report (routes, parts/pagination, cash-band rule, booking_id on drill rows);
  - phaseBKA5b (the documents routes);
  - phaseAPW1 (the client and file open);
  - phaseAPUI5.
- No server change.
- Carried over from AP-BK: run **Q-1612** with the fixture "ZZ App Sales NoP5" (see /app/memory/test_credentials.md, "App track fixtures"). Link a phone as that person (the Owner approves through the website API), scan all 3 wizard steps with no confirm, then the bookings list and detail; then unlink.

## Decisions
- **List:**
  - search, the server's filters, server pagination (parts) with infinite scroll;
  - pull-to-refresh and skeletons;
  - the row shows booking no, flat, customer, status and dues the way the server returns them.
- **Detail:**
  - a header (number, flat, customer, status);
  - the plan timeline;
  - the ledger (only if the server gives it to this person; a 403 → "You don't have access to the ledger");
  - the cash band (only when the server returns it, under ruling B);
  - demands;
  - the documents bundle (each opens through the BKA5b request → file → AP-W1 open/share);
  - the actions menu from `/actions`, with refusal reasons in plain words. In this pocket, actions show as "Coming soon" except "Record payment", which shows "Coming soon (P26)".
- **Drill:** report drill rows that carry booking_id open the booking detail.
- **Cache:** in memory only, wiped on lock, unlink and background > 5 min.

## Requirements
- REQ-1670 [event] When the user opens Bookings, the app shall list exactly the server's bookings for this person, page by page.
- REQ-1671 [event] When the user opens a booking, the app shall show the header, timeline, demands and documents, and the ledger and cash band only if the server returns them.
- REQ-1672 [event] When the user taps a report drill row with a booking, the app shall open that booking.
- REQ-1673 [state] While locked or after unlink, no booking data shall remain in memory.

## Quality
```
Q-1620  Tag: Trust.List
        Scale: bookings missing/extra/different vs the website list for the same person
        Meter: Owner + the NoP5 fixture; all pages joined vs the website's /bookings answer
        Must: 0
        Plan: 0
Q-1621  Tag: Trust.Detail
        Scale: figures differing between the app's detail and the website's detail
        Meter: 20 bookings (with payments, cancelled, with P5 for the Owner)
        Must: 0
        Plan: 0
Q-1622  Tag: Privacy.P5
        Scale: P5/cash text on list/detail/wizard for the NoP5 fixture
        Meter: a screen-text scan
        Must: 0
        Plan: 0
Q-1623  Tag: Speed.Motion
        Scale: dropped frames scrolling 300 bookings and opening a detail (web meter)
        Meter: 3 runs
        Must: ≤ 8 %
        Plan: ≤ 5 %
```
