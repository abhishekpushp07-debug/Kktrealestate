# Phase A6: Journeys (acceptance criteria)

The golden-rule proof carries over. In addition, the INV, PRJ and ENQ goldens have 0 differences.

- **JRN-480 SAL-1 register**
  - steps: Open Powerful → Sales & Bookings → SAL-1.
  - expected:
    - Rose & gold crown, monthly bars and the cubes.
    - The register rows equal the classic booking-register.
    - Rows open the booking.
- **JRN-481 SAL-2 velocity**
  - steps: Open SAL-2 → Velocity for one project.
  - expected:
    - Units per month (12-month average) and months of stock left equal the classic sales-velocity.
    - Monthly figures equal the classic sales-summary.
- **JRN-482 SAL-3 discounts and price changes**
  - steps: Open SAL-3 → Discounts, then Price changes.
  - expected:
    - Discount rows show "Recorded by", never "approved by".
    - Totals equal the classic discount-register.
    - Price changes show each rate card in activation order, with the change vs the previous card per flat type and the applied date.
- **JRN-483 SAL-4 team**
  - steps: Open SAL-4 → People and Conversion.
  - expected:
    - Each person's bookings, ₹ booked, discount % and cancellations equal the classic sales-team report.
    - Leads → booked % equals ENQ-5 for that person.
- **JRN-484 SAL-5 health**
  - steps: Open SAL-5 → At risk, and tap a row.
  - expected:
    - Each booking sits in one band by the classic rule, with its "why".
    - Counts equal the classic booking-health.
    - The row opens the booking.
- **JRN-485 Account figures only**
  - steps: Open SAL-1…5 and their exports as accounts.ao.
  - expected:
    - ₹ booked and Average ticket show the Agreement value.
    - List value, discounts and average rate are hidden.
    - SAL-3 shows only Price changes.
    - The leak scan finds 0 P5 words or values in JSON, PDF and Excel.
- **JRN-486 Permissions and cards**
  - steps:
    1. As a user without `reports.discount_register.view`, open Sales & Bookings.
    2. Then open the hub as Owner.
  - expected:
    - For that user, SAL-3 is hidden, and its API, drill and export return 403.
    - As Owner, the hub has a Sales & Bookings group of bookmark cards with photos and live headlines.
    - The Universal hero is still the largest card.
- **JRN-487 Phone, exports and freshness**
  - steps:
    1. At 390 px open every SAL tab.
    2. Export each report.
    3. Record a ₹1,000 tscheck receipt and reopen SAL-4 and SAL-5.
  - expected:
    - No sideways scroll.
    - The Royal PDF has page x of y and the filters, and the Excel has a Data sheet.
    - The receipt shows at once in received ₹, and in health if it changes the band.
