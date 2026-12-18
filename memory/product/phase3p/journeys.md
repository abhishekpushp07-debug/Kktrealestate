# Phase 3P: Journeys (acceptance criteria)

Logins are in `/app/memory/test_credentials.md`. Money is in whole ₹. Every earlier journey stays valid. JRN-35 (template must total 100 %) still holds for payment plan templates.

**Test data rules**
- Name every test record `tscheck-3p-*`: a test project, towers "tscheck-3p-Olive" and "tscheck-3p-Rose", stages, customers.
- Never touch the owner's own data: Veena Vatika, its towers, ORION plans, the "orion" floor template, customers PUSHKAR and GOPAL (CUST-2627-7941).
- Purge the test records after the run.

**Example used throughout**
- Olive stage plan: Booking, Casting, Slab 1, Slab 2, Slab 3, Slab 4.
- Rose stage plan: Booking, Casting, Slab 1, Slab 2.
- Olive – CLP: Booking 10 %, Casting 10 %, Slab 1 20 %, Slab 2 20 %, Slab 3 20 %, Slab 4 20 %.
- Rose – CLP: Booking 10 %, Casting 30 %, Slab 1 30 %, Slab 2 30 %.
- Flat price ₹1 Cr with Account ₹40 L and P5 ₹60 L, GST 1 %, billed P5-first (3A).

## 3P-A Master lists refresh instantly
- **JRN-321 New flat type shows in the floor template at once**
  - steps: In Masters → Flat types, create "tscheck-3p-FT". Without reloading the page, open Masters → Floor templates → New and open a position's Flat type dropdown.
  - expected: "tscheck-3p-FT" is in the list. A floor template using it saves successfully.
- **JRN-322 Any master change reaches every dropdown**
  - steps:
    1. As user A, create a stage "tscheck-3p-Casting" and rename a room type.
    2. Without reloading, open the stage plan form and a flat type form.
    3. As user B, already logged in in another browser, open the same forms within 60 seconds.
    4. Deactivate the test stage as A.
  - expected:
    - A sees the new stage and the new room type name at once.
    - B sees them on opening, within 60 s.
    - After deactivation, the stage disappears from new-plan dropdowns. Existing plans that use it are unchanged.

## 3P-B Tower stage plan
- **JRN-323 Create Olive's stage plan**
  - steps: Masters → Stage plans → New. Pick the test project, then tower Olive. Use "Copy from" a template, edit the list to Booking, Casting, Slab 1 … Slab 4, name it "Olive stage plan" and save. Open Olive on the Construction screen.
  - expected:
    - The toast "Olive stage plan saved" appears.
    - The Construction screen lists exactly these 6 stages in this order.
    - The stage plan list shows "Olive stage plan · tscheck-3p-Olive".
- **JRN-324 One stage plan per tower, and protected stages**
  - steps:
    1. Start a new stage plan for Olive again.
    2. Later, with Casting completed and Olive – CLP saved, try to remove Casting.
    3. Try to remove Slab 2, which is not complete but is used by Olive – CLP.
  - expected:
    - Step 1 opens the existing plan with "Olive already has a stage plan — editing it".
    - Step 2 is blocked with "Completed stages can't be removed or moved".
    - Step 3 is blocked with "Used by payment plan Olive – CLP — change the plan first".
- **JRN-325 Existing towers show their stage plan**
  - steps: Open Masters → Stage plans.
  - expected:
    - The owner's Veena Vatika towers appear as "Block A stage plan" and "TOWER B stage plan", with the same 10 stages as today.
    - The 4 old templates appear under "Template — for copying".
    - No stage on any existing tower changed.

## 3P-C Tower payment plan
- **JRN-326 One payment plan per tower, built from each tower's own stages**
  - steps:
    1. Masters → Payment plans → New. "Which towers is this for?": pick Olive and Rose.
    2. Fill Olive with 10/10/20/20/20/20 and Rose with 10/30/30/20.
    3. Fix Rose to 10/30/30/30 and save.
  - expected:
    - Two sections open. Olive lists its 6 stages, Rose its 4, each in its own order with its own name box ("tscheck-3p-Olive – CLP", "tscheck-3p-Rose – CLP").
    - After step 2, Save is disabled and shows "Rose: 90 % — add 10 %".
    - After step 3, the toast reads "2 payment plans created: …".
    - Olive's plan is attached only to Olive and Rose's only to Rose. Each is that tower's default.
- **JRN-327 Copy from a template**
  - steps: New payment plan for Olive, then "Copy % from template" with a template whose rows include a stage not in Olive's plan.
  - expected:
    - Matching stages get the template's %.
    - Each non-matching row is listed as "Not copied — stage not in this tower's plan".
    - The template itself is unchanged.
- **JRN-328 Tower without a stage plan**
  - steps: Add a third test tower with no stage plan, then start a payment plan and select it.
  - expected: The tower shows "<tower> has no stage plan yet — Create stage plan" with a link, and no stage rows open for it.
- **JRN-329 A plan can't be shared**
  - steps: Try (UI or API) to attach Olive – CLP to Rose. Separately, try to save a plan row whose stage is not in Olive's stage plan.
  - expected:
    - The attach is refused with "A payment plan belongs to one tower — copy it instead".
    - The save is refused with "Stage <name> is not in Olive's stage plan".
    - No change in the DB.
- **JRN-330 Older plans keep working**
  - steps: Open an existing demo booking's tower on the booking form, and the Masters plan list.
  - expected:
    - The older shared plans are listed as "Older shared plan" and can still be picked where they applied before.
    - Existing bookings' schedules, ledgers and amounts are identical to before this phase (same checksum).

## 3P-D Stage completed → dues
- **JRN-331 Booking bill**
  - steps: Book a test customer on an Olive flat at the example price with Olive – CLP.
  - expected:
    - At booking: Account ₹4,00,000 + GST ₹4,000, and P5 ₹6,00,000.
    - Only Olive's plans are offered. Rose – CLP is not in the list.
- **JRN-332 Mark Casting, then Slab 1, complete**
  - steps: On the Construction screen mark Olive's Casting complete, then Slab 1.
  - expected:
    - After Casting: one new P5 bill of ₹10,00,000, with Account still ₹4,00,000 in total.
    - After Slab 1: one new P5 bill of ₹20,00,000, for a cumulative P5 of ₹36,00,000.
    - Each bill appears on the booking ledger, in Payment dues and on the portal schedule with the same amounts.
- **JRN-333 No double bills, no zero bills**
  - steps: Mark Casting complete again (re-save the same stage). On Rose, mark "Casting" complete while the Rose booking's plan has 0 % on a stage, then mark that 0 % stage complete.
  - expected:
    - Re-saving Casting raises no new bill.
    - The 0 % stage raises no bill, no letter and no notification.

## 3P-E Customer create
- **JRN-334 One clean save**
  - steps: New customer with name, phone, PAN, pincode 846004, occupation, income band, source, preferred channel WhatsApp, preferred language Hindi, then Save. Press Save twice quickly on a second new customer.
  - expected:
    - Exactly one toast, "Customer CUST-xxxx created", and the customer page opens.
    - Every entered field, including the preferred channel and language, is shown on the profile.
    - The double press creates exactly one customer.
- **JRN-335 Errors save nothing**
  - steps:
    1. Enter pincode "84600" and Save.
    2. Fix the pincode, enter an email "abc@", then Save.
    3. Fix the email, use the phone of an existing test customer, then Save.
  - expected:
    - Step 1: "Pincode must be 6 digits" next to the field.
    - Step 2: a plain email message next to the field.
    - Step 3: "Phone already on CUST-xxxx — Open that profile", with a working link.
    - After each failure, the customer count is unchanged.
- **JRN-336 Edit saves everything at once**
  - steps: Edit the JRN-334 customer, change the city and the preferred language, then Save.
  - expected: One toast, "Customer updated". Both changes are visible after a reload, with no error toast.
- **JRN-337 Duplicate GOPAL removed**
  - steps: Search customers for "GOPAL", then "PUSHKAR".
  - expected:
    - One GOPAL is found (CUST-2627-7941).
    - CUST-2627-7942 is gone, with an audit row for its removal.
    - PUSHKAR (CUST-2627-7943) is unchanged.

## 3P-F Booking reaches the price step
- **JRN-338 Price the flat inside the booking form**
  - steps: As Owner, start a booking, pick a customer, then an Olive flat with no price.
  - expected:
    - Next is disabled with the visible line "This flat has no price yet".
    - The "Set this flat's price" panel appears. Enter the flat rate per sq ft (₹ fills in), parking and maintenance, then save.
    - Next becomes enabled. The Price & Plan step shows the costing locked.
    - Masters → Flat cost shows the same price for that flat.
- **JRN-339 No permission, no area, not available**
  - steps:
    1. As a Sales user without flat-cost edit permission, pick an unpriced flat.
    2. Pick a flat whose type has no saleable area.
    3. Look at a Booked flat.
  - expected:
    - Step 1 shows "Ask Accounts or the Owner to set this flat's price" with no edit fields.
    - Step 2 shows "Saleable area missing — set it on the flat type".
    - Step 3 offers no inline price panel.
    - In every case Next shows its reason as visible text.
- **JRN-341 Day-1 from zero, exactly as a new user would do it** (added after the owner asked, 2026-11-23: "why couldn't you test like a person in the proper flow")
  - steps: In the browser as the Owner, use only brand-new records. Do not reuse any existing master, project, tower, plan or customer.
    1. Create a flat type with rooms and a saleable area.
    2. Create a floor template using that flat type.
    3. Create construction stages Booking, Casting, Slab 1 and Slab 2.
    4. Create a project.
    5. Add a tower to it and generate floors and flats from the floor template.
    6. Create the tower's stage plan.
    7. Create the tower's payment plan from that stage plan.
    8. Price a flat, in Masters or inline in the booking.
    9. Create a customer.
    10. Book the flat: project → tower → flat → price → plan → confirm.
    11. Mark Casting complete on the Construction screen.
    12. Record a payment against the raised bill.
    13. Open Payment dues and the Universal report.
  - expected:
    - Every step can be done from the screens alone, with no dead end, no error toast and no technical text.
    - Each step leads clearly to the next.
    - The booking bill and the Casting bill appear with the right amounts.
    - The payment produces its receipt or GST invoice.
    - The bill shows as paid, or part-paid, on the booking ledger.
    - The booking appears in Payment dues and the Universal report.
    - Every point where a first-time user could get stuck or confused is listed with a screenshot.
- **JRN-340 Nothing else changed**
  - steps: Run a sample of earlier journeys:
    - 3A: JRN-303 and JRN-309
    - 3J: booking price locked
    - the R1 Universal report tie-out
  - expected: All pass as before, and the Universal report "Ties to ledger ✓" still shows.
