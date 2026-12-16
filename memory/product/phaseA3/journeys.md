# Phase A3: Journeys (acceptance criteria)

Every journey also carries the golden-rule proof:
- the harness is identical;
- the FIN/CUS golden has 0 differences;
- tie-out 0;
- oldmodel 8/8;
- Q-96 identical;
- the suites give 0 new failures;
- CI clean;
- served == fresh.

None of JRN-408…446 is superseded.

- **JRN-447 See the building**
  - steps:
    1. Sign in as Owner.
    2. Open Building view and pick a project.
  - expected:
    - A skyline shows every tower side by side, heights in proportion, each with its counts.
    - Tapping a tower opens its elevation: floors bottom to top, flats as windows in status colours with numbers, podium/refuge/skip floors as labelled bands, a roof crown with the name and a plinth with counts.
- **JRN-448 Lenses**
  - steps: Switch the lens to Type, then Price, Days unsold and Facing. Tap the "Hold" legend chip.
  - expected:
    - The tiles recolour per lens, with a legend and counts.
    - The Hold chip highlights only the held flats.
    - Status colours carry glyphs.
    - The Price lens is absent for a user who can't see prices.
- **JRN-449 Flat card**
  - steps: Tap an Available flat, a held flat and a booked flat.
  - expected:
    - Each card shows number, tower, floor, type, area, facing, price (if permitted) and status.
    - The held flat shows by, for, since, expires and reason.
    - The booked flat links to its booking and offers no status change.
- **JRN-450 Change one flat in one step**
  - steps:
    1. Hold an Available flat (7 days default, reason "Reserved for owner").
    2. Change it straight to Blocked with a note.
    3. Change it to Not for sale.
    4. Change it back to Available.
  - expected:
    - Each step is one action and works.
    - Audit and flat history show every step.
    - A hold no longer needs a release first.
- **JRN-451 Many flats at once**
  - steps:
    1. Tap a floor label.
    2. Add two tiles from another floor.
    3. Choose Hold for 3 days.
    4. Undo within 15 seconds.
  - expected:
    - All selected flats except Booked/Sold are held.
    - The result reads "N changed, M skipped (Booked)".
    - Undo restores every changed flat exactly.
- **JRN-452 Somebody else got there first**
  - steps:
    1. Load the view in two sessions.
    2. In session B, book a flat.
    3. In session A, select it with two others and block them.
  - expected:
    - The booked flat is skipped with "changed by someone — refresh".
    - The other two are blocked.
    - No booked flat ever changes status.
- **JRN-453 Release another person's hold**
  - steps: As a sales user without `inventory.hold.release_any`, try to release the Owner's hold, then do it as Owner.
  - expected:
    - The sales user is refused with a clear message.
    - The Owner can release it with a reason.
    - The new permission appears in Roles.
- **JRN-454 Booking wizard picker**
  - steps:
    1. Start a booking.
    2. In the flat picker tap a flat held by someone else, then an Available one.
  - expected:
    - The held flat shows its holder and expiry. A permitted user can open Change status, release it, and then pick it at once.
    - An Available flat offers "Hold for this customer".
    - Completing the booking gives the same agreement value, Account amount and ledger as before A3.
- **JRN-455 Old paths still work**
  - steps: Use the existing grid → FlatDrawer → Hold / Block / Release, and the tower bulk status.
  - expected:
    - Both still work with their old request shapes.
    - They follow the same unified rules.
    - The expiry sweep still auto-releases expired holds.
- **JRN-456 Phone building**
  - steps: At 390 px open Building view, swipe between towers and long-press to select tiles.
  - expected:
    - One tower per screen, sticky floor labels, tiles ≥ 28 px.
    - The page has no sideways scroll.
    - The change panel opens as a bottom sheet.
- **JRN-457 INV-1 Flat Status Board**
  - steps: Open Reports → Powerful → Inventories → INV-1.
  - expected:
    - It has the Teal & pearl crown, the tabs and the cubes.
    - The Building tab shows the elevation.
    - Counts equal the classic inventory-status report, and every cube drills.
- **JRN-458 INV-2 Unsold & price list**
  - steps: Open INV-2 and filter to one tower and 2 BHK.
  - expected:
    - Unsold units, sq ft, value, average rate and days unsold equal the classic price-list for the same filter.
    - The days-unsold definition is shown.
- **JRN-459 INV-3 Rate realisation**
  - steps: Open INV-3 as Owner, then as accounts.ao.
  - expected:
    - Owner: sold vs unsold per type and realised vs list rate equal the classic realised-rate report.
    - accounts.ao: realised rate and discount are hidden, with no P5 word anywhere.
- **JRN-460 INV-4 Holds & blocks**
  - steps: Open INV-4 → Holds, tap a hold row and extend it by 7 days.
  - expected:
    - Expiring-in-7-days and the timeline match the hold-register.
    - The extension shows at once, and is audited.
- **JRN-461 INV-5 Parking**
  - steps: Open INV-5.
  - expected:
    - Slots, allotted, free and blocked equal the classic parking report.
    - Add-ons shows booked add-ons, or "No add-ons recorded".
- **JRN-462 Royal cards**
  - steps: Open the Reports hub and the Powerful landing.
  - expected:
    - An Inventories group of Teal & pearl bookmark cards with related photos.
    - INV-1 reads "Available N" and INV-2 "Unsold ₹", equal to their reports.
    - accounts.ao sees no P5 word.
- **JRN-463 Exports**
  - steps: Export INV-1…5 to PDF and Excel.
  - expected:
    - Royal PDF with page x of y and filters.
    - Excel with crown, sheets, a Data sheet and ₹ formats.
    - Figures equal the screen, and the P5 strip applies.
