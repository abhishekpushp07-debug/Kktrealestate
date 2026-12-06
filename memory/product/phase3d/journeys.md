# Phase 3D: Journeys (acceptance criteria)

Logins are in `/app/memory/test_credentials.md`. Money is in whole ₹. Earlier journeys stay valid. JRN-341 (Day-1 from zero, in phase3p/journeys.md) is re-run in full as part of this phase.

Name test records `tscheck-3d-*`. Do not touch the owner's data:
- Veena Vatika, with Block A and TOWER B
- the ORION plans and the "orion" floor template
- flat types "3 BHK C" and "5", and the stage "BRICK WORK"
- customers PUSHKAR and GOPAL CUST-2627-7941
- the SGH demo

The example: ₹1 Cr, Account ₹40 L + P5 ₹60 L, GST 1 %. The plan is a user stage "tscheck-3d-Olive booking" at 10 %, Casting 30 %, Slab 1 30 % and Slab 2 30 %.

- **JRN-342 User's own booking stage bills at booking**
  - superseded: [none]. This tightens JRN-331 for user-made booking stages.
  - steps:
    1. Create the stage "tscheck-3d-Olive booking".
    2. In the payment plan, check its row's "Due when".
    3. Book a flat on that plan.
  - expected:
    - Creating the stage shows "Tip: a payment plan row for this stage can be due on the booking date".
    - The row is preselected "On booking date".
    - Right after confirming the booking, it has bills P5 ₹6,00,000 + Account ₹4,00,000 + GST ₹4,000, and the booking page shows them, not "Billed ₹0".
- **JRN-343 Changing "Due when"**
  - steps: Set the Casting row to "On booking date" on a new test plan, then book.
  - expected:
    - Both rows bill at booking: cumulative 40 % → P5 ₹36,00,000 + Account ₹4,00,000 + GST ₹4,000.
    - Marking Casting complete later raises no second Casting bill.
- **JRN-344 Stage bill display**
  - steps: Mark Casting complete on the JRN-342 booking. Open the stage-complete dialog first, then the bills list.
  - expected:
    - The dialog shows the preview ("+P5 ₹30,00,000") within 3 s.
    - The bills list shows "Casting 30 %" and "cumulative 40 %".
- **JRN-345 Flats get their area**
  - steps:
    1. Create flat type "tscheck-3d-3BHK" with Saleable / Super built-up 1,500 sq ft.
    2. Create a floor template using it and check the area option.
    3. Generate a tower's floors from it.
    4. Open a flat.
  - expected:
    - The flat type form uses plain area labels and has no "Legacy area".
    - The area option is ON by default.
    - Every flat shows saleable area 1,500 sq ft, and only one figure, never "Not set".
- **JRN-346 Area fixes inside the booking form**
  - steps:
    1. On a test flat whose own area was cleared but whose flat type has 1,500, start a booking.
    2. Then do the same on a flat whose type also has no area.
  - expected:
    - The first offers "Use the flat type's saleable area (1,500 sq ft)". One click and Next works.
    - The second shows "Saleable area missing — set it for this flat", and its link opens that flat's area edit.
- **JRN-347 New tower starts clean, made in one go**
  - steps:
    1. In New tower, enter 3 floors and pick a floor template, then save.
    2. Open its Construction screen.
    3. Open Masters → Stage Plans → New for it.
  - expected:
    - The toast reads "Tower … created — 3 floors, N flats", and every flat is there.
    - The Construction screen shows "No stage plan yet — Create stage plan".
    - The stage form starts empty, with "Copy from" and "Clear all".
    - The project's "Upcoming stage" is not "BRICK WORK" or any company stage.
- **JRN-348 Existing towers unchanged**
  - steps: Compare every existing tower's construction stages, and every existing booking's bills and ledger, before and after.
  - expected: Identical (extended Q-96 checksum, including the blocks' construction stages).
- **JRN-349 What's left panel**
  - steps: On the new test project, watch the "What's left" panel after each step: tower, floors, stage plan, payment plan, prices.
  - expected:
    - The counts are always right, never "Tower has no floors" when floors exist and never "0 towers" when one exists.
    - It lists the stage plan, payment plan and pricing steps, each with a working link, and ticks each one off when done.
- **JRN-350 Booking form shows the right split**
  - steps: Book at ₹1 Cr with P5 ₹60 L / Account ₹40 L, and look at the sidebar and the Confirm step at 1280 px.
  - expected:
    - The sidebar and Confirm show P5 mode ₹60,00,000 and Account ₹40,00,000, the same as the price card and the saved booking.
    - The flat type appears by name, the area as "1,500 sq ft", and the schedule table is fully visible.
- **JRN-351 New booking from the customer page**
  - steps: Open a test customer, then click New booking.
  - expected: The customer is already chosen. The form starts at the flat choice.
- **JRN-352 Payment numbers**
  - steps: Record a P5 payment and a bank (Account) payment.
  - expected: The toast, the receipts list and the ledger show P5/2627/xxxxx and KKT/INV/2627/xxxxx as the main numbers, the same as on the PDFs.
- **JRN-353 Small finish**
  - steps: Open several Masters screens and the New stage panel at 1280 px. Open Payment dues and the Universal report for the test booking.
  - expected:
    - The breadcrumb reads "Masters > …".
    - The panel is fully on screen.
    - "Ties to ledger ✓" is visible on Payment dues and on the Universal report.
- **JRN-354 Day-1 from zero again**
  - steps: Re-run JRN-341 in full from empty masters in the browser.
  - expected: 0 blocker and 0 high friction points. The flow completes with the JRN-342 amounts, payment documents with ₹, and the booking in Payment dues and the Universal report.
