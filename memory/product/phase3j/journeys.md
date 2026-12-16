# Phase 3J: Journeys (acceptance criteria) — v2

Logins: `/app/memory/test_credentials.md`. Example flat: 1,250 sq ft saleable. Money in whole ₹.
superseded: JRN-209, JRN-210, JRN-212, JRN-213, JRN-215, JRN-218, JRN-219, JRN-222 (v1 figures / v1 model) — replaced below with the same ids and v2 expected results.

## 3J-A Masters → Flat cost & parking
- **JRN-199** Attach parking to flats
  - steps: As admin open Masters → Flat cost & parking → Parking & flats; filter a tower; attach a free slot to a flat with none; attach a second slot to the same flat; detach one.
  - expected: Chips update at once; the free list shrinks / grows; a flat shows "No parking" when none; the same slot can't be attached to two flats (second attempt: "This parking was just attached to another flat").
- **JRN-200** Set a flat's cost per sq ft
  - steps: Open Flat cost for the flat; flat rate ₹4,500 per sq ft; parking Fixed ₹3,00,000; maintenance ₹150 per sq ft; other costs Club ₹50 per sq ft and Legal Fixed ₹25,000; Save cost.
  - expected: Flat ₹56,25,000; parking ₹3,00,000; maintenance ₹1,87,500; other costs ₹87,500; total ₹62,00,000; status "Ready for booking"; optional GST presets show "off".
- **JRN-201** Type the total, the rate fills in
  - steps: In maintenance type the total ₹3,00,000 instead of the rate.
  - expected: Rate shows ₹240.00 per sq ft; saved as a fixed amount; reopening shows ₹3,00,000 as typed.
- **JRN-202** Parking per sq ft
  - steps: Set parking to Per sq ft ₹200.
  - expected: Parking ₹2,50,000 (× 1,250 saleable).
- **JRN-203** No area, no per-sq-ft
  - steps: Open a flat without saleable area.
  - expected: Per-sq-ft entry disabled with "Add the saleable area first"; flat not Ready for booking.
- **JRN-204** Apply to many flats
  - steps: Select a tower's floors 2–5, apply rate ₹4,600 per sq ft + maintenance ₹150 per sq ft; review preview; confirm.
  - expected: Preview lists each flat with its own area-based totals; after confirm each flat's cost equals its own area × rate.
- **JRN-205** Booked flat is locked
  - steps: Open Flat cost for a booked flat; try to edit (UI and API).
  - expected: Fields locked with "Booked — change the price through the booking's agreement revision"; API refused.
- **JRN-206** One place to edit
  - steps: Open the project Pricing tab and the flat drawer for the same flat.
  - expected: Same figures, read-only, with "Edit in Flat cost" opening the master; Sales sees Flat cost read-only.
- **JRN-228** Apply to many skips booked flats
  - steps: Select a floor with 1 booked and 3 available flats; apply a new rate; confirm.
  - expected: Preview and result say "1 booked flat skipped"; the booked flat and its booking unchanged; the 3 others take the new rate.
- **JRN-245** Optional GST preset in Masters
  - steps: On a flat's maintenance line switch GST on (shows 18 %); save; start a booking on that flat.
  - expected: The booking price card starts with GST on maintenance on at 18 %; other flats unaffected; switch can still be turned off at booking.

## 3J-B Booking
- **JRN-207** Only ready flats can be picked
  - steps: As sales, New booking → pick customer → project → tower → floor.
  - expected: Ready Available flats selectable; uncosted flats show "Cost not set", held / booked flats show their reason.
- **JRN-208** Price fills in and is locked
  - steps: Pick the JRN-200 flat; go to Price.
  - expected: Saleable area 1,250 sq ft (no other area shown); flat ₹56,25,000, parking ₹3,00,000, maintenance ₹1,87,500, other costs ₹87,500 — all with lock icons, not editable.
- **JRN-241** Owner's ₹92 lakh example
  - steps: Cost a flat with flat Fixed ₹85,00,000, parking Fixed ₹5,00,000, maintenance Fixed ₹2,00,000, no other costs; book it with P5 mode ₹50,00,000.
  - expected: Total (before GST) ₹92,00,000; Account ₹42,00,000; GST on account 1 % = ₹42,000; Total agreement value ₹42,42,000; Total P5 mode ₹50,00,000; Total deal value ₹92,42,000. Repeat with parking ₹4,00,000 + other cost ₹1,00,000: identical totals.
- **JRN-209** v2 — discount and 1 %
  - steps: On the JRN-200 flat: discount ₹100 per sq ft with reason; P5 mode ₹16,00,000.
  - expected: Discount ₹1,25,000; flat after discount ₹55,00,000; Total (before GST) ₹60,75,000; Account ₹44,75,000; GST 1 % ₹44,750; Total agreement value ₹45,19,750; Total P5 mode ₹16,00,000; Total deal value ₹61,19,750. No 18 % line anywhere.
- **JRN-210** v2 — above ₹45 lakh, 5 %
  - steps: Change P5 mode to ₹8,00,000.
  - expected: Account ₹52,75,000; GST switches to 5 % = ₹2,63,750; Total agreement value ₹55,38,750; Total deal value ₹63,38,750.
- **JRN-211** Threshold edge
  - steps: Set Account to exactly ₹45,00,000, then ₹45,00,001.
  - expected: 1 % at ₹45,00,000; 5 % at ₹45,00,001.
- **JRN-212** v2 — typing account fills P5 mode
  - steps: Type Account ₹40,00,000.
  - expected: P5 mode fills ₹20,75,000; they always add up to Total (before GST) ₹60,75,000.
- **JRN-213** v2 — GST rate set by hand
  - steps: Change GST on account to 5 % while Account is ₹44,75,000; change the split; tap "use auto".
  - expected: Stays 5 % with "set by you" through split changes; "use auto" returns to the threshold rule.
- **JRN-242** Optional GST switches
  - steps: In the JRN-209 booking switch on GST on maintenance; then also on parking; then change the maintenance rate to 12 %; then switch both off.
  - expected: Maintenance on (18 %): +₹33,750 → agreement ₹45,53,500, deal ₹61,53,500; parking on (18 %): +₹54,000 → agreement ₹46,07,500, deal ₹62,07,500; maintenance at 12 % = ₹22,500 with "set by you"; both off → back to agreement ₹45,19,750, deal ₹61,19,750. The 1 % / 5 % choice never changes because of optional GST.
- **JRN-214** Discount rules
  - steps: Type a discount total, then switch to per sq ft; try a discount above the flat value; try a discount without reason.
  - expected: Per sq ft = total ÷ 1,250; above flat value refused; Next disabled with "Pick the discount reason".
- **JRN-215** v2 — P5 mode empty → can't continue
  - steps: Leave P5 mode empty.
  - expected: Next disabled with "Type the P5 mode amount (0 is allowed)".
- **JRN-229** Account can't be zero
  - steps: Type P5 mode equal to the whole Total (before GST); then send the same booking straight to the API.
  - expected: Next disabled with "Account can't be ₹0 — the agreement needs a value"; the API refuses it; no booking created.
- **JRN-216** Tamper refused
  - steps: Send POST /api/bookings with a changed flat value, parking, maintenance or other cost.
  - expected: Refused ("The flat's cost changed — review the price"); no booking created.
- **JRN-217** Booking saved = snapshot
  - steps: Confirm the JRN-209 booking; change another flat's cost in Masters; reopen the booking.
  - expected: Booking page, Customer 360 and cost sheet PDF show exactly the JRN-209 figures and the three totals.

## 3J-C Bills and everything downstream
- **JRN-218** v2 — bills per share, everything through the plan
  - steps: On the JRN-209 booking with a plan line 10 % on booking, open Bills raised.
  - expected: P5 mode bill 10 % × ₹16,00,000 = ₹1,60,000 (no GST); Account bill 10 % × ₹44,75,000 = ₹4,47,500 + GST ₹4,475; no separate parking, maintenance or other-cost bill; Σ of all plan lines = the three totals exactly.
- **JRN-219** v2 — payments and outstanding
  - steps: Post a receipt by payment method "P5 mode" and one by bank; open Outstanding, Customer status, booking page.
  - expected: The P5 mode receipt settles P5 bills, the bank receipt Account bills (oldest first, as today); outstanding per share correct; Customer status shows Total deal value ₹61,19,750, Total agreement value ₹45,19,750, Total P5 mode ₹16,00,000.
- **JRN-220** Revision uses the same card
  - steps: Open Agreement revision on the booking; change the discount, the split and a GST switch.
  - expected: Same price card; locked lines locked; new figures follow the v2 model; bills re-based as today.
- **JRN-221** Cancel, transfer, waiver unchanged
  - steps: Run the story's cancel → refund, a transfer and a waiver on new-model bookings.
  - expected: Same behaviour and tie-outs as before 3J.
- **JRN-244** Three totals on every record
  - steps: Open the bookings list, a booking page, Customer 360, Bills raised booking view, Customer status, Outstanding, Bills vs Collection, P5 mode vs Account, Discount register, Bookings register, Home; export bookings to Excel and PDF.
  - expected: Each shows Total deal value, Total agreement value and Total P5 mode with identical figures for the same booking; list / report totals = Σ of the bookings.
- **JRN-243** The word "cash" is gone
  - steps: Walk every menu, page, report title / header, the payment form, Roznamcha, System Health; download a receipt, cost sheet, demand letter and an export; scan their text.
  - expected: 0 occurrences of "cash" (any case); the payment method reads "P5 mode"; the report reads "P5 mode vs Account"; Roznamcha shows "Opening P5" / "P5 in hand".
- **JRN-222** v2 — reports and documents speak the new model
  - steps: Open Customer status, Bills vs Collection, Price list & unsold stock, Discount register, P5 mode vs Account; download cost sheet, booking form, allotment letter, demand letter, receipt.
  - expected: Total agreement value = Account + GST everywhere; price list shows Flat value / Parking / Maintenance / Other costs / Total and "Cost not set" count; documents show only saleable area; the P5 part shown only where the cash part was shown before.

## 3J-D Start fresh
- **JRN-223** Preview starts fresh
  - steps: After the purge and rebuild, open Bookings, Payments, Home, Reports.
  - expected: Only v2 demo bookings exist (with every REQ-417 example); projects, flats, parking, customers, leads, masters, users and activity log counts unchanged; the 07:36 UTC backup exists; nightly refresh resumed and produces v2 data.
- **JRN-224** Start fresh on a copy (production tool)
  - steps: As Super Admin on a throw-away copy, Admin → Start fresh; read the counts; type the confirmation.
  - expected: Backup made first; all bookings and their records removed; kept records unchanged; an activity-log entry; a user without Super Admin can't see the action.
- **JRN-225** Old-model booking still opens
  - steps: On a copy with an old-model booking, open it and the reports.
  - expected: No errors; labelled "Old price model"; price read-only; three totals shown, mapped per REQ-419.

## 3J-E Proof
- **JRN-226** Pricing table
  - steps: Run the pricing test table.
  - expected: ≥ 30 cases incl. JRN-241 / 209 / 210 / 211 / 242 figures, 0 differences.
- **JRN-227** Gates hold
  - steps: Full suites (both modes), tieout, matrix, integrity, db audit on the rebuilt demo / medium / volume; Elite perf; no-cash-word scan.
  - expected: 0 failed; new tie-out laws pass; booking create p95 ≤ 259 ms; 50/50 reports ≤ 300 ms; Home ≤ 200 ms; 0 visible "cash".
