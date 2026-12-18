# Phase 3D: Day-1 flow from zero. Every first-time step works and leads to the next

Version: phase-3D (2026-11-23, night). This phase comes from JRN-341, a test from an empty start in the browser, run after the owner asked: "why couldn't you test like a person in the proper flow … I think this is pretty simple".

The live site starts completely empty, so this exact flow is what the team does on day 1. Publishing waits for this phase. 3R (Royal finish) goes on after it.

The owner's flow is:
1. Project.
2. Flat type.
3. Floor template from the flat type.
4. Construction stages.
5. Tower with floors and flats.
6. The tower's stage plan.
7. The tower's payment plan from that stage plan.
8. The flat's price.
9. Customer.
10. Booking.
11. Stage completion raises dues.
12. Payment.
13. Reports.

Standing rule (owner): "Be sensitive to what you have already built. Do not break things while making new ones." Changes are additive. Existing bookings, bills, receipts, plans, towers' stages and numbering are unchanged.

## Findings that drive this phase (tester, JRN-341, 2026-11-23 19:1x–19:4x UTC)
- The whole flow can be done, and the amounts and documents are right:
  - P5-first billing: ₹6 L P5 + ₹4 L Account + ₹4,000 GST, then Casting +₹30 L.
  - P5/2627/00030 and KKT/INV/2627/00027 come out with ₹.
- It is not first-time friendly:
  - F1 to F17 are listed below.
  - The REQ-574 interpretation ("a stage named Booking is due on the booking date") was built only for the built-in Booking stage. A stage the user makes, like the owner's "Olive booking", bills nothing at booking.

## Owner decision, 2026-11-23 (night)
- "Show this update to customers" in the stage-complete dialog stays ON by default. Customers are told by default.

## Functional requirements

### 3D-A Booking instalment (F1, F7)
- REQ-604 [always] Each payment plan row shall show "Due when" with two choices: "On booking date" and "When this stage is completed".
- REQ-605 [event] When a payment plan row's stage name contains "booking" (any case, e.g. "Olive booking"), or it is the built-in Booking stage, the system shall preselect "On booking date" for that row (interpreted).
- REQ-606 [event] When a booking is confirmed, the system shall raise the bill for every "On booking date" row at once. Under P5-first, the booking page then shows the billed amount, not "Billed ₹0 · Settled".
- REQ-607 [unwanted] If a user creates a construction stage whose name contains "booking", then the system shall show the info line "Tip: a payment plan row for this stage can be due on the booking date" (no block).

### 3D-B Floors and flats get their area from the flat type (F2, F4, F6, F13)
- REQ-608 [always] "Fill saleable area & rate from the flat type" shall be ON by default on floor templates, and when floors are generated or applied.
- REQ-609 [event] When flats are generated from a flat type that has a saleable area, the system shall store that saleable area on each flat.
- REQ-610 [state] While a flat has no saleable area but its flat type has one, the booking form shall offer "Use the flat type's saleable area (1,500 sq ft)". One click saves it to the flat and continues.
- REQ-611 [unwanted] If neither the flat nor its flat type has a saleable area, then the booking form shall show "Saleable area missing — set it for this flat" with a link that opens that flat's area edit.
- REQ-612 [always] The flat page shall show one saleable area figure, never "Not set" next to a value.
- REQ-613 [always] The flat type form shall label areas in plain words: Carpet, Built-up, Saleable / Super built-up. "Saleable area" shall map to the area the booking uses. No technical words such as "Legacy area" or codes shall be shown (interpreted).

### 3D-C A new tower starts clean (F5, F8, F9)
- REQ-614 [event] When a new tower is created, the system shall give it no construction stages until its stage plan is saved.
- REQ-615 [state] While a tower has no stage plan, its Construction screen shall show "No stage plan yet — Create stage plan", with a link.
- REQ-616 [always] Towers that already have bookings or completed stages shall keep their current stages exactly as today.
- REQ-617 [event] When a stage plan is created for a tower with no stages, the stage form shall start empty, with "Copy from" and "Clear all" available.
- REQ-618 [optional] Where the user picks a floor template in the New tower form, the system shall create all floors and their flats from it in one save, with a toast such as "Tower Olive created — 10 floors, 40 flats". The template can still be changed per floor.
- REQ-619 [unwanted] If applying a floor template to a floor fails, then the system shall show the reason, and the floor shall stay unchanged.
- REQ-620 [always] The project's "What's left" panel shall count towers, floors and flats correctly.
- REQ-621 [always] The "What's left" panel shall list these steps in order, each with a link to the screen that finishes it: flats priced, the stage plan per tower, the payment plan per tower.

### 3D-D Booking form correctness (F3, F14, F17)
- REQ-622 [always] The booking form sidebar and the Confirm step shall show the same P5 mode and Account amounts as the price card and the saved booking.
- REQ-623 [always] The booking form shall show flat-type names, not codes.
- REQ-624 [always] The Confirm step shall show the saleable area value, never "— sq.ft".
- REQ-625 [always] The payment schedule table on the booking form shall be fully visible at 1280 px.
- REQ-626 [event] When "New booking" is opened from a customer's page, the system shall preselect that customer.

### 3D-E Payments, bills and stage completion display (F10, F11, F12)
- REQ-627 [always] The payment toast, the receipts list and the booking ledger shall show the official document number (P5/2627/xxxxx for P5 mode, KKT/INV/2627/xxxxx for the tax invoice-cum-receipt) as the main number.
- REQ-628 [always] Bill lists shall show each stage bill's own plan %, e.g. "Casting 30 %", with the running total shown separately as "cumulative 40 %".
- REQ-629 [event] When a stage-complete dialog opens, the system shall show the dues preview within 3 seconds.
- REQ-630 [unwanted] If the dues preview fails, then the stage-complete dialog shall show "Preview unavailable — completing will still raise the right bills" instead of a spinner that never ends.

### 3D-F Small finish (F15, F16, Step 13)
- REQ-631 [always] The breadcrumbs on Masters screens shall read "Masters > …".
- REQ-632 [always] Side panels such as the New stage form shall open fully on screen at 1280 px.
- REQ-633 [always] Payment dues and the Universal report shall show "Ties to ledger ✓" when the figures tie out. This is the R1 behaviour and must hold in report mode too.

## Quality requirements
```
Q-102  Tag: Usability.Day1
       Scale: blocker or high friction points found by a fresh run of JRN-341 from zero in the browser
       Meter: e2e tester, browser, from empty masters
       Must: 0 blockers, 0 high
       Plan: 0 blockers, 0 high, ≤ 3 medium
Q-103  Tag: Money.Correctness
       Scale: ₹ difference between the bills raised (booking + each stage) and plan % × deal under P5-first, Account 10 % cap
       Meter: JRN-342..344 + tie-out laws
       Must: ₹0
       Plan: ₹0
Q-104  Tag: Regression.NoBreak
       Scale: new failures in the full suite, tie-out, old-model checks; changed existing bookings, bills, receipts, ledgers or towers' stages
       Meter: full suite, tie-out runner, oldmodel 8/8, Q-96 checksum extended to the blocks' construction stages
       Must: 0
       Plan: 0
Q-105  Tag: Speed.Day1
       Scale: minutes for a first-time user to go from an empty start to a confirmed booking with its bill, unaided
       Meter: human (owner)
       Must: ≤ 20 min (estimate)
       Plan: ≤ 10 min
```
