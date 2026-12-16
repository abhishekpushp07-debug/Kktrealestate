# Phase AP-PR (MASTER_PLAN P20 + P21): Present mode in the app

- Phase version: phase-appr. Builder: e1_expo_frontend_dev. /app/mobile only. On main (R12, whose BKA1a/BKA1b/BKA3b routes are live on preview).
- Read first:
  - phaseBKA1/requirement.md and journeys.md (the server rules for inventory, Present and price);
  - phaseBKA3a/3b (the customers, hold, release and undo routes);
  - MASTER_PLAN P20 and P21 (the item lists);
  - phaseAPW1 (the write client and PIN sheet you built);
  - phaseAPUI5 (the look).
- No server change. If a needed route is missing, stop and write it down.

## What the owner gets
- **Staff view, "Sales"** (a Home tile; its name follows the approved 2×3 grid; if the grid has no free slot, it goes inside the existing Sales/Booking entry):
  - Projects (with photos) → Towers → the building grid (floor × flat, colour by status, legend, filters for BHK/area/facing/floor, light pinch/scroll) → the flat card.
  - The flat card shows what the server gives this person, through the price route (P5 only if the person has the P5 right, exactly as the server answers).
  - **Hold / release / undo** come from the BKA3b routes through the write client, if the person's rights allow (the server decides; if the server needs a PIN stamp, the PIN sheet asks for it).
  - "Book this flat" is shown disabled with "Coming soon" until P22. It does nothing yet.
- **Present mode** (for showing a customer):
  - Entered from the flat card or the project, with a clear "Present" banner. The bottom bar is hidden.
  - Uses ONLY the Present routes (`/present`, `/present/cost-sheet`): display status (never the real one), project media, CMS hero/video/tour/brochure/map, floor plans, the customer cost sheet at list price (Account only), and the plan chooser with its milestone schedule.
  - A full-screen "Show customer" cost sheet (large, clean, the A-UI5 Pearl look by default).
  - CMS video, tour and map links open outside the app.
  - The customer can browse flats of the same tower inside Present mode, and nothing else.
  - **Exiting Present needs the PIN** (the existing app PIN check, not a server write stamp).
  - Media is cached for the session only, and wiped on lock, unlink or exit.
  - Share cost sheet PDF: only if a server route gives a flat-level customer cost-sheet PDF. If none exists, leave the share out and write it down. Never build a PDF in the app.
- `COST_NOT_SET` → "Price not set yet for this flat". `PLAN_NOT_APPLICABLE` → that plan is hidden.
- Emergency Lock, the white curtain and the screenshot block behave exactly as on every other screen.

## Requirements
- REQ-1650 [event] When the user opens a tower, the app shall show the server's grid, the same as the website's grid.
- REQ-1651 [state] While Present mode is on, the app shall call only the Present routes and show no P5, cash, hold, booking or real-status data.
- REQ-1652 [event] When the user tries to leave Present mode, the app shall ask for the PIN.
- REQ-1653 [event] When a person with the right holds, releases or undoes a flat, the app shall use the write client and show the server's answer.
- REQ-1654 [unwanted] If the cost isn't set or a plan isn't applicable, then the app shall show the friendly text or hide the plan.

## Quality
```
Q-1600  Tag: Privacy.Present
        Scale: forbidden fields/words visible in Present mode (P5, cash, hold detail, booking ids, real status)
        Meter: screen-text scan over Present screens for 30 flats (Available/Hold/Booked/Sold mix) + the network log (only Present routes called)
        Must: 0
        Plan: 0
Q-1601  Tag: Trust.Grid
        Scale: cells whose status/flat differ from the website grid
        Meter: 3 towers, app grid vs the website grid
        Must: 0
        Plan: 0
Q-1602  Tag: Trust.CostSheet
        Scale: cost-sheet figures differing from the server's present cost sheet
        Meter: 50 flats, app screen figures vs the API answer
        Must: 0
        Plan: 0
Q-1603  Tag: Speed.Motion
        Scale: dropped frames scrolling a 20-floor grid and opening a flat card (web meter)
        Meter: 3 runs
        Must: ≤ 8 %
        Plan: ≤ 5 %
```
