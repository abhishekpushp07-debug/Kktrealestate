# Phase 3P: Priority fixes. The tower → stage plan → payment plan chain, instant master lists, customer create, booking price

Version: phase-3P (2026-11-23, evening). The owner found these while testing the preview himself. Publishing waits until this phase passes.

Standing rule (owner): "Be sensitive to what you have already built. Do not break things while making new ones." We are at the end stage. Every change is additive and in small pockets. Existing bookings, bills, receipts, GST, P5, numbering, reports and the 3A Agreement gate stay exactly as they are.

## Owner decisions, 2026-11-23 evening (recorded literally where it matters)
1. **One stage plan belongs to exactly one tower.** "one stage planning will also be attached to only one tower".
2. **One payment plan belongs to exactly one tower.** "one payment plan will only be attached to one tower". If two towers have the same plan, there are two payment plans, each with its own name: "I do not want any confusion just for the sake of making fewer entries. I will make more entries, and that is fine".
3. **Order of work:**
   1. Build the tower's stages (its stage plan).
   2. Build the payment plan.
   3. When building it, the form asks which towers it is for.
   4. If two towers are selected, each tower opens its own stages (from that tower's stage plan) in its own section, and the owner fills the % separately for each.
4. **A payment plan template is only a shortcut to copy from.** "I should only get the template to just copy it directly".
5. **A flat with no price can be priced right inside the booking form**, and the price is saved to Masters → Flat cost.
6. **Remove the duplicate "GOPAL" test customer on the preview.** There are 2 GOPAL records, not 3: CUST-2627-7941 at 13:56 and CUST-2627-7942 at 13:57. Keep 7941 and remove 7942. Neither has bookings or payments.

## Root causes found (orchestrator, from the preview DB and server logs)
- **P1, flat type missing from the floor template.** Master create/update never refreshes the catalogue cache:
  - `bump_version()` in `routers/catalogues.py` is never called from `routers/master.py`.
  - The cache is kept at three levels: a server cache of 300 s, an HTTP `max-age=300`, and the client's in-memory + IndexedDB copy in `hooks/useCatalogues.js`. None of them is refreshed.
  - The owner created "3 BHK C" and "5" at 13:25 and 13:31. The "orion" floor template made at 13:33 could only offer the older types.
- **P2/P3, payment plan not linked.** The payment plan template form (`pages/masters/PaymentPlanTemplates.jsx`) lists all 18 master stages.
  - It has no tower field and no stage plan field.
  - Dues are raised by `stage_id` only when the stage is in the tower's `construction_stage_sequence`. A plan stage outside it never bills.
- **P4, customer errors.** `CustomerForm.jsx` makes two calls. The first, `POST /customers`, returns 201. The second, `PATCH /customers/{id}/profile`, returns 422 because `ProfileIn` in `routers/crm.py` is strict and rejects `preferred_channel` and `preferred_language`. The owner saw the error and retried, which gave 409 "already exists". Logs show 201 → 422 → 409 → 409.
- **P5, booking Next always grey.** None of the 48 flats in Veena Vatika has a saved cost, so `flat_cost.ready` is false. Step 0 `canNext` needs it, and the reason is easy to miss.

## Goal
One clear, connected chain:
1. Tower.
2. The tower's own stage plan.
3. The tower's own payment plan(s), built on exactly those stages.
4. The booking on a flat of that tower.
5. Marking a stage complete raises the right bill under the 3A P5-first rule.

Alongside that: master lists refresh instantly everywhere, a customer is created in one clean save, and a booking can always reach the price step, with the flat priced inline if needed.

## Terms
- **Tower stage plan:** the named, ordered list of stages owned by one tower (e.g. "Olive stage plan": Booking, Casting, Slab 1 … Slab 4). It is the same thing as the tower's construction stages. There is one source of truth: what the Construction screen shows is what billing uses.
- **Stage plan template:** a reusable list in Masters, used only to copy from.
- **Tower payment plan:** a named plan owned by one tower, whose rows are that tower's stages with a % each.
- **Payment plan template:** a reusable set of %s, used only to copy from.

## Functional requirements

### 3P-A Master lists refresh instantly (P1)
- REQ-553 [event] When a user creates, edits, deactivates or deletes any master item (flat type, stage, room type, area type, parking type and every other master), the system shall show the change in every dropdown for that user without a page reload.
- REQ-554 [event] When another user's master change is saved, the system shall show it in this user's dropdowns the next time a form is opened, within 60 seconds at most.
- REQ-555 [event] When a new flat type is saved, the system shall list it in the floor template "Flat type" dropdown immediately.
- REQ-556 [unwanted] If a master list cannot be refreshed, then the system shall keep the last good list with the line "List may be out of date — Refresh" and a Refresh button.

### 3P-B Tower stage plan (P2, owner decision 1)
- REQ-557 [always] Each tower shall have at most one stage plan, with a name and an ordered list of stages.
- REQ-558 [event] When a user creates a stage plan, the system shall ask for one project and one tower first.
- REQ-559 [optional] Where the user picks "Copy from", the system shall prefill the stages from a stage plan template or from another tower's stage plan, which the user can then edit.
- REQ-560 [event] When a tower stage plan is saved, the system shall make it that tower's construction stages, the same list shown on the Construction screen.
- REQ-561 [unwanted] If the chosen tower already has a stage plan, then the system shall open that plan for editing instead of creating a second one, with the line "Olive already has a stage plan — editing it".
- REQ-562 [unwanted] If a tower has completed stages, then the system shall block removing or reordering those completed stages, with the line "Completed stages can't be removed or moved".
- REQ-563 [unwanted] If a stage is used by any payment plan of that tower, then the system shall block removing that stage, with the line "Used by payment plan <name> — change the plan first".
- REQ-564 [always] The system shall show existing towers' construction stages as "<Tower name> stage plan", with no data change (interpreted).
- REQ-565 [always] The system shall keep the four existing stage plan templates in Masters, labelled "Template — for copying", with no data change.

### 3P-C Tower payment plan (P2, P3, owner decisions 2–4)
- REQ-566 [always] Each payment plan shall belong to exactly one tower.
- REQ-567 [always] A tower may have more than one payment plan, for example CLP and Down payment, each with its own name, and one marked default (interpreted).
- REQ-568 [event] When a user starts a new payment plan, the system shall first ask "Which towers is this for?" with a multi-select of the project's towers.
- REQ-569 [state] While a selected tower has no stage plan, the system shall show "Olive has no stage plan yet — Create stage plan" next to that tower, and shall not open stages for it.
- REQ-570 [event] When towers are selected, the system shall open one section per tower, each listing that tower's stage plan stages in order with a % box per stage.
- REQ-571 [always] Each tower section shall carry its own plan name, prefilled as "<Tower> – <plan name>", which is editable and unique within that tower.
- REQ-572 [optional] Where the user picks "Copy % from template", the system shall prefill the % by matching stages, and shall list each template row with no matching stage in that tower as "Not copied — stage not in this tower's plan".
- REQ-573 [always] A stage left blank or at 0 % shall not be billed and shall not appear on the customer's schedule.
- REQ-574 [always] A stage named "Booking" shall be due on the booking date (interpreted).
- REQ-575 [always] Every other stage shall be due when that stage is marked complete on the tower.
- REQ-576 [optional] Where the user adds a time-based row ("N days after booking"), the system shall accept it alongside the stage rows, as today.
- REQ-577 [always] Each tower section shall show a live total, and Save shall stay disabled until every section totals exactly 100 %, with the line "Olive: 90 % — add 10 %".
- REQ-578 [event] When the user saves, the system shall create one separate payment plan per selected tower, each attached to only that tower, with the toast "2 payment plans created: Olive – CLP, Rose – CLP".
- REQ-579 [event] When a tower gets its first payment plan, the system shall mark it as that tower's default.
- REQ-580 [unwanted] If a payment plan stage is not in its tower's stage plan (for example, after an edit elsewhere), then the system shall refuse the save with "Stage <name> is not in Olive's stage plan".
- REQ-581 [unwanted] If anyone tries to attach a tower payment plan to a second tower, then the system shall refuse with "A payment plan belongs to one tower — copy it instead".
- REQ-582 [always] The system shall keep existing payment plans, including ones shared by several towers or the whole project, working for existing and new bookings, labelled "Older shared plan", with no data change (interpreted).
- REQ-583 [always] The system shall keep the existing payment plan templates in Masters, labelled "Template — for copying".
- REQ-584 [always] The booking form shall offer only the payment plans of the booked flat's tower, plus any older shared plans that apply to that tower, as today.

### 3P-D Stage completed → dues (P3)
- REQ-585 [event] When a stage is marked complete on a tower, the system shall raise, for every active booking in that tower, the bills for that stage's % under the booking's billing rule (3A P5-first, Account capped at 10 % of Account until the agreement).
- REQ-586 [event] When a stage with 0 % or no row in the plan is marked complete, the system shall raise no bill and send no letter.
- REQ-587 [unwanted] If the same stage is marked complete twice, then the system shall raise no second bill.
- REQ-588 [always] Each raised bill shall appear on the booking's ledger, in Payment dues and on the customer portal schedule, with the same amounts.

### 3P-E Customer create in one clean save (P4, owner decision 6)
- REQ-589 [event] When a user saves a new customer, the system shall save the customer and all profile details in one step, either all of it or none of it.
- REQ-590 [event] When the save succeeds, the system shall show exactly one toast, "Customer CUST-xxxx created", and open the customer's page.
- REQ-591 [unwanted] If any field is invalid (pincode, email, phone, PAN, Aadhaar, a list value), then the system shall save nothing and shall show the message next to that field, in plain words, for example "Pincode must be 6 digits".
- REQ-592 [unwanted] If the phone or PAN already belongs to a customer, then the system shall save nothing and shall show "Phone already on CUST-xxxx — Open that profile".
- REQ-593 [unwanted] If the user presses Save twice, then the system shall create only one customer.
- REQ-594 [event] When a user edits an existing customer, the system shall save every field in one step with the same message rules.
- REQ-595 [event] When the orchestrator's clean-up runs, the system shall remove the duplicate customer CUST-2627-7942 (GOPAL, 13:57) on the preview only, keep CUST-2627-7941 and PUSHKAR, and write an audit row.

### 3P-F Booking always reaches the price step (P5, owner decision 5)
- REQ-596 [state] While the Next button on the booking form is disabled, the system shall show the reason as a visible line under the button, not only as a tooltip, for example "This flat has no price yet".
- REQ-597 [state] While the selected flat has no saved price, the system shall show a "Set this flat's price" panel inside the booking form.
- REQ-598 [always] The inline price panel shall offer the same fields and rules as Masters → Flat cost: flat rate, parking, maintenance and other costs, each per sq ft of saleable area ⇄ fixed ₹.
- REQ-599 [event] When the inline price is saved, the system shall save it to that flat's Flat cost record, the same record Masters shows.
- REQ-600 [event] When the inline price is saved, the system shall enable Next with the price filled in, locked as in 3J.
- REQ-601 [unwanted] If the user lacks permission to edit flat cost, then the system shall show "Ask Accounts or the Owner to set this flat's price" with no edit fields.
- REQ-602 [unwanted] If the flat has no saleable area, then the system shall show "Saleable area missing — set it on the flat type" with a link.
- REQ-603 [unwanted] If the flat is already Booked or Blocked, then the system shall not offer the inline price panel.

## Quality requirements
```
Q-94   Tag: Money.Correctness
       Scale: ₹ difference between the bills raised on stage completion and the plan % × deal under the booking's rule
       Meter: Olive journey (JRN-326..328) + existing tie-out laws, automated
       Must: ₹0
       Plan: ₹0
Q-95   Tag: Regression.NoBreak
       Scale: failing tests in the full suite, the tie-out laws and the old-model checks (8/8)
       Meter: full pytest suite in both modes, tie-out runner, old-model checks
       Must: 0 new failures
       Plan: 0 failures
Q-96   Tag: Data.Safety
       Scale: changed documents in existing bookings, demands, receipts, ledgers and payment plans used by bookings
       Meter: before/after checksum of those collections on the preview, excluding test records
       Must: 0
       Plan: 0
Q-97   Tag: Masters.Freshness
       Scale: seconds from saving a master item to it appearing in a dropdown (same user · other user)
       Meter: browser check, 5 trials
       Must: ≤ 1 s · ≤ 60 s
       Plan: instant · ≤ 30 s
Q-98   Tag: Customer.NoDuplicates
       Scale: customers created per Save press, including double clicks and retries after an error
       Meter: browser + API check, 5 trials
       Must: exactly 1 on success, 0 on any error
       Plan: same
Q-99   Tag: Usability.PlanSetup
       Scale: minutes for the owner to create a stage plan + payment plan for 2 towers unaided
       Meter: human
       Must: ≤ 10 min (estimate)
       Plan: ≤ 5 min
Q-100  Tag: Speed.Forms
       Scale: ms server time to save a payment plan for 2 towers · to save an inline flat price · to create a customer
       Meter: API timing, p95 of 10
       Must: ≤ 800 ms
       Plan: ≤ 300 ms
Q-101  Tag: Usability.BookingBlockers
       Scale: booking-form disabled states with no visible reason
       Meter: browser walk through each step
       Must: 0
       Plan: 0
```
