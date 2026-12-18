# 3T fixes after tester iteration 37 (gates6)

## Fix 1: screen = saved amount under project rounding
- `lib/money.js` `roundRule` mirrors `price_model.round_rule` (half-up, ties away from zero). Used in Flat cost lines and summary, and in the booking SetFlatPrice (same CostEditor). The booking price card shows a note next to the server value.
- GET `/api/flat-cost/{id}` and the list add `rounding` (the project setting, additive).
- Note shown when rounding changed it: "Rounded to nearest ₹100 (project setting) from ₹56,39,334".
- Flat types are company-wide, not tied to a project, so the type form shows the unrounded lump sum. A project's rounding is applied when its flats are priced.
- Area/rate shown as stored (up to 2 decimals) via `num2`: Flat cost header and table, booking wizard, price card, flat drawer, floor designer, fill-areas list, type form/More, floor templates, Masters list.
- Browser (C890-101, Shree Ganesh Heights, nearest_100): head "saleable 1,234.56 sq ft"; line "₹4,567.89/sq ft × 1,234.56 sq ft = ₹56,39,300"; total ₹58,86,212 = server totals.
- `test_lump_sum_parity_with_project_rounding`: 56 pairs × none/nearest_100/nearest_1000, frontend fn vs `cost_totals`: 0 mismatches.

## Fix 2: JRN-383 Confirm on Tower A (done by main agent in the browser)
- Preview: "5 flats will get their area from their flat type · 1 booked flat skipped · 0 flats have a type with no area". Confirm: "5 flats now have their saleable area".
- DB: A-101/A-103/A-201/A-202/A-204 filled with 1450/1050/1450/1450/1050; A-102 (booked) unchanged; 1 new `block.fill_saleable_areas` audit entry; price_paise/cost/cost_summary/pricing_status/status unchanged on all 32 Tower A flats.
- The old `--undo` did NOT restore after a fill. It skipped flats that already had an area. Fixed:
  - `--undo` puts the real area back.
  - `--reblank` returns the seeded empty state.
  - Both only touch a flat whose area is still empty, still the original value, or still what the fill wrote.
  - Audit entries are append-only and kept. The script prints the fill audit id it reversed.
- Round trip run: reblank → undo (matches seed_state originals) → reblank. Tower A is back to the seeded state (6 flats with no area, money unchanged).
- The `--undo` run deleted the unused "T3T Studio" type, as designed. It was re-inserted with the same id from its create audit entry, so the tester seed is intact.

## Gates
- S8 golden (record 954c0f7 → working tree): 302 compared, 0 differences, 0 added fields, 13 order-only.
- Tie-out kkt_volume: 510 PASS, 0 failed. Oldmodel 8/8. Q-96 IDENTICAL. CI BUILD CLEAN.
- Full suite (clean rerun, 3f file separately):
  - 1192 passed, 12 skipped, 3 failed.
  - 3f: 79 passed, 1 failed. This is the known baseline `test_f5_project_statement_needs_project`.
  - All 3 failures point at tester data from iteration 37. That data was copied into the kkt_test snapshot after gates5 passed. None of these code paths changed in this fix.
    1. chronology: tscheck-3t bookings dated 24 Nov, but their leads were created 25 Nov IST. Proven from the failing rows.
    2. put_plans: 409 naming the tscheck tower "tscheck bk 741842" with no stages. Proven from the error message.
    3. rate-card: skipped_no_rate 33. In kkt_test, 19 of the 29 available flats with no rate are in tscheck towers. This one is very likely tester data, but not fully proven.
  - The first gates6 full run is invalid: my own targeted run collided with it on the shared kkt_test database. The clean rerun is the one reported.
