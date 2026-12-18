# Phase 3J: Flat cost & booking price — one costing, set once in Masters, used at booking (v2)

Version: phase-3J v2 (2026-11-21, after owner's ₹92 lakh example). Feature: F-60, F-61, F-62 (see `../overview.md`). Locked rules: `/app/memory/HANDOFF.md` §3, §5, §10 — this phase changes §5 rule 2 (Masters hub gains "Flat cost & parking"), the §3 "Flat pricing" / "Booking pricing snapshot" model for new bookings, and the word "Cash" everywhere (→ "P5 mode"), by explicit owner instruction. Owner mockups (direction): Parking & flats `https://static.prod-images.emergentagent.com/jobs/90518795-f9b3-40f3-9c5d-e1eeb6a74f82/images/4add623614dec95bcc9239c4d2905e36de0399c45b5428a1c051ada4efba439a.jpeg`, Flat cost `https://static.prod-images.emergentagent.com/jobs/90518795-f9b3-40f3-9c5d-e1eeb6a74f82/images/982ad28cb7a80c54f87022c30041758bf1aa84eaf61efbb55f30cb6b165fcd95.jpeg`, Booking price v2 `https://static.prod-images.emergentagent.com/jobs/90518795-f9b3-40f3-9c5d-e1eeb6a74f82/images/400947817970ef1a42795087acabd975e87c04bbe4993aa11927ff67f2c2b402.jpeg` (v2 model below overrides the mockup's totals: maintenance and other costs are now inside the split).

**Superseded from v1:** the v1 money model (split on Flat + parking only; maintenance / other costs outside the split with automatic 18 % GST; "Package deal cost" / "Final cost"; separate maintenance / other-cost bills; JRN-209/210/212/213/218/219 v1 figures). Owner 2026-11-21: "Flat ₹85 L + parking ₹5 L + maintenance ₹2 L = ₹92 L; he pays ₹50 L in cash and ₹42 L in account; 50 L + 1 % on 42 L … GST on agreement, on parking, on maintenance stays — but optional … no separate 18 %, only 1 %/5 % on the account part … keep everything, just optional … maintenance and other charges through the payment plan instalments … rename cash everywhere to P5 mode … show all three totals in all the records: Total deal value, Total agreement value, Total P5 mode."

## Goal
Owner: "this is the most sensitive part". Two stages, never mixed: (1) **back office, in Masters** — every flat gets its parking attached and its full cost set (flat rate, parking, maintenance, other costs); only then is the flat "Ready for booking"; (2) **at booking** — the sales person picks customer → project → tower → floor → flat; the flat's costing fills in by itself, locked; the sales person may change only the discount, the P5 mode / Account split and the GST settings. One total, split two ways, GST only on the account side. Every record shows three totals: **Total deal value, Total agreement value, Total P5 mode**. The word "cash" is never shown.

## The money model (new bookings) — the single source of truth
All amounts in whole rupees (HANDOFF rule 8). "Per sq ft" always means × the flat's saleable area.
```
Flat value            = flat rate per sq ft × saleable area  (or fixed ₹; project rounding applies)       LOCKED
Discount              = ₹ per sq ft × saleable area  ⇄  ₹ total, on the flat value only                 EDITABLE (reason if > 0)
Flat after discount   = Flat value − Discount
Parking               = per sq ft × area or fixed ₹ (one line for all slots attached)                   LOCKED
Maintenance           = per sq ft × area or fixed ₹ (no months multiplier)                              LOCKED
Other costs           = Σ lines, each per sq ft × area or fixed ₹                                       LOCKED
Total (before GST)    = Flat after discount + Parking + Maintenance + Other costs
P5 mode               = typed ₹ (empty until typed; 0 allowed)                                          EDITABLE
Account (RERA)        = Total (before GST) − P5 mode   (typing either fills the other; must be > 0)      EDITABLE
GST on account        = Account × rate;  rate auto = 1 % if Account ≤ ₹45,00,000, else 5 %              ON by default, RATE EDITABLE (0–28 %)
GST on parking        = Parking × rate                                                                  OPTIONAL, OFF by default; when on, auto 18 %, editable
GST on maintenance    = Maintenance × rate                                                              OPTIONAL, OFF by default; when on, auto 18 %, editable
GST on each other cost= line × rate                                                                     OPTIONAL, OFF by default; when on, auto 18 %, editable
Total GST             = GST on account + every optional GST that is on
Total agreement value = Account + Total GST                     (GST is always on the account side)
Total P5 mode         = P5 mode                                 (never carries GST)
Total deal value      = Total P5 mode + Total agreement value
```
The 1 % / 5 % test uses only Account before GST (no carpet-area test; owner 2026-11-20). Optional GST defaults (on/off + rate) can be preset per flat in Masters and changed at booking.

**Owner's example (must reproduce to the rupee):** flat ₹85,00,000 + parking ₹5,00,000 + maintenance ₹2,00,000 = **₹92,00,000**; P5 mode ₹50,00,000 → Account ₹42,00,000; GST 1 % = ₹42,000; optional GSTs off → **Total agreement value ₹42,42,000 · Total P5 mode ₹50,00,000 · Total deal value ₹92,42,000**. Same with parking ₹4,00,000 + other charge ₹1,00,000 → identical totals. With GST on maintenance switched on (18 % → ₹36,000): agreement ₹42,78,000, deal ₹92,78,000.

## Functional requirements

### 3J-A Masters → "Flat cost & parking" (one master, two tabs) — built (commit ca76b3f), keep
- REQ-386 [always] The Masters hub shall have one master "Flat cost & parking" with two tabs, "Flat cost" and "Parking & flats"; it shall be the only place where a flat's cost and its parking are edited; the project Pricing tab and the flat drawer show the same figures read-only with "Edit in Flat cost".
- REQ-387 [always] "Parking & flats" shall list flats (filter Project → Tower → Floor) with saleable area and attached parking chips, and a "Free parking" list; a flat may have 0, 1 or many slots; a slot belongs to at most one flat.
- REQ-388 [event] When the user attaches or detaches a slot, the system shall save it immediately; a slot taken by another flat meanwhile shall be refused with "This parking was just attached to another flat".
- REQ-389 [always] "Flat cost" shall show for one flat: project · tower · floor · flat · type and its saleable area, then 1 Flat rate, 2 Parking, 3 Maintenance, 4 Other costs, and a summary card (Flat, Parking, Maintenance, Other costs, Total) with "Save cost".
- REQ-390 [always] Every cost line shall offer "Per sq ft" or "Fixed amount"; typing the rate fills the total and typing the total fills the rate (2 decimals); the mode typed is the one stored.
- REQ-391 [always] Maintenance shall have no months multiplier, named "Maintenance".
- REQ-392 [always] Other costs shall be lines picked from the charge-type master, with "+ Add other cost". For new-model bookings they are collected through the payment plan (REQ-410); the charge type's own billing time applies only to charges added to a booking later by hand. (v2)
- REQ-393 [state] While a flat has no saleable area, per-sq-ft entry is disabled with "Add the saleable area first".
- REQ-394 [always] A flat is "Ready for booking" only when saleable area > 0 and flat value > 0 are saved; shown on Flat cost, unit grid and stacking plan.
- REQ-395 [always] "Apply to many flats" sets the same lines on every selected flat (tower / floor / flat type), per-sq-ft lines recomputed with each flat's area, after a preview.
- REQ-396 [state] While a flat is Booked or Sold, its cost and parking are locked with "Booked — change the price through the booking's agreement revision".
- REQ-422 [unwanted] If "Apply to many flats" includes Booked / Sold flats, they are left unchanged with "N booked flats skipped".
- REQ-397 [always] Editing a flat's cost never changes an existing booking.
- REQ-398 [always] Only users with the pricing permission edit Flat cost and Parking & flats; Sales sees them read-only.
- REQ-439 [always] Parking, maintenance and each other-cost line in Flat cost shall carry an optional GST preset (off by default; when on, rate 18 % editable 0–28 %), used as the starting point at booking. (v2, interpreted from "rkho sab bas optional")

### 3J-B Booking → step 1 "Who" and step 2 "Price & Plan" (3 steps kept)
- REQ-399 [always] Step 1 asks customer, then project → tower → floor → flat; only Available + Ready flats are selectable; others show why ("Cost not set", "On hold", "Booked").
- REQ-400 [always] Only the saleable area is shown as the flat's area on screen, customer documents and the portal.
- REQ-401 [always] Step 2 "Price" fills in from the flat's cost: flat rate × area and flat value, parking with slot chips, maintenance, other costs — each locked with a lock icon.
- REQ-402 [always] The discount is one field just below the flat value, ₹ per sq ft ⇄ ₹ total, on the flat value only, with the 3E discount reason required when > 0; it can't exceed the flat value.
- REQ-403 [always] "P5 mode and account" shall show Total (before GST), then P5 mode (₹, empty until typed, 0 allowed) and Account (RERA) (₹); typing either fills the other so they always add up to Total (before GST). (v2)
- REQ-404 [always] GST on account is auto 1 % when Account ≤ ₹45,00,000 and 5 % above, recalculated live, rate editable 0–28 %; once edited it stays and shows "set by you · use auto".
- REQ-405 [always] GST on parking, on maintenance and on each other cost shall each have an on/off switch (starting from the flat's Masters preset, off by default) and, when on, a rate auto 18 % editable 0–28 % with "set by you · use auto"; no optional GST is ever applied unless switched on. (v2)
- REQ-406 [always] The price card shall show, in this order: Flat value, Discount, Flat after discount, Parking, Maintenance, Other costs, **Total (before GST)**, P5 mode, Account, GST on account, each optional GST that is on, then the three totals **Total agreement value**, **Total P5 mode**, **Total deal value** — exactly the money model. (v2)
- REQ-407 [unwanted] If P5 mode is empty or the split doesn't add up, Next stays disabled with the reason ("Type the P5 mode amount (0 is allowed)").
- REQ-423 [unwanted] If Account is ₹0, Next stays disabled with "Account can't be ₹0 — the agreement needs a value", and the server refuses the same booking.
- REQ-424 [always] The automatic rate on account uses only the ₹45,00,000 test on Account before GST; editable for exceptions.
- REQ-408 [always] The server recomputes every figure from the flat's saved cost and the editable inputs (discount, split, GST switches / rates) and refuses a booking whose locked lines differ from the flat's saved cost ("The flat's cost changed — review the price").
- REQ-409 [always] The booking stores a complete price snapshot (every line, mode, rate, area, each GST switch / rate / source auto-or-set-by-you, and every total incl. the three totals) so later Masters edits never move it.

### 3J-C Bills, payments and everything downstream
- REQ-410 [always] Plan instalments are raised per share: P5 mode bills = plan % × P5 mode (no GST); Account bills = plan % × Account, with every GST that is on (account + optional) raised in the same proportion. Parking, maintenance and other costs are inside the split — no separate parking / maintenance / other-cost bills for new-model bookings. Last line absorbs remainders (rule 8). (v2)
- REQ-411 [always] Charges added to a booking later by hand (charge types, extra charges, manual demands) work as today, on the Account side, with their own GST. (v2)
- REQ-412 [always] Auto allocation, outstanding, ageing, waivers, credit notes, receipts, refunds, cancellation (forfeit = other income), transfer and agreement revision work unchanged on the new snapshot; a receipt by payment method "P5 mode" goes to the P5 share as cash receipts do today; agreement revision uses the same price card (discount, split, GST switches / rates editable; locked lines locked).
- REQ-440 [always] Every booking record shall show the three totals — **Total deal value, Total agreement value, Total P5 mode** — with the same figures: bookings list (columns), booking page header, Customer 360, Bills raised booking view, booking-level reports (Customer status, Outstanding, Bills vs Collection, P5 mode vs Account, Discount register, Bookings register), Home / period summaries that total bookings, and every export (Excel / CSV / PDF). (v2)
- REQ-441 [always] The word "Cash" (and "cash") shall not appear anywhere the user can see — screens, menus, reports and their titles, exports, documents, PDFs, messages, reminders, portal, System Health: the off-book share and the payment method are "P5 mode"; cash in hand / opening cash / cash day book become "P5 in hand" / "Opening P5" / Roznamcha ("P5 day book"); "Cash vs Account" becomes "P5 mode vs Account"; where cash means money in general (e.g. "cash flow") use "Money" ("Money flow"). Internal field names and stored values stay unchanged (labels only, no data migration). (v2)
- REQ-413 [always] Every surface that shows agreement / P5 / account / GST / parking / charges (booking page, Customer 360, Bills raised, Roznamcha, Home, all 50 reports, documents: cost sheet, booking form, allotment letter, demand letters, receipts, portal) uses the money model's names and figures; "Total agreement value" = Account + Total GST everywhere.
- REQ-414 [always] Documents keep today's rule for which documents show the off-book (P5) part — documents that hid the cash part hide the P5 part; only the saleable area is shown.
- REQ-415 [always] Price list & unsold stock shows per flat: Flat value, Parking, Maintenance, Other costs, Total (before GST), and a "Cost not set" count. (v2)
- REQ-419 [always] Old-model bookings (production until Start fresh) open and report without errors, labelled "Old price model", price read-only, and show the three totals mapped from their snapshot: Total P5 mode = cash component; Total agreement value = account component + agreement GST; Total deal value = everything the customer owes for the booking (agreement + P5 + additional charges + their GST). (v2)

### 3J-D Start fresh (owner: "all bookings so far are test — delete them")
- REQ-416 [always] On preview, all bookings and everything hanging off them are removed after a full backup; flats return to Available; projects, towers, flats, parking, customers, leads, visits, masters, users and the activity log are kept. (DONE on preview 2026-11-21 07:36 UTC, backup `test_database-20261121T073649Z.archive.gz` + off-cluster copy.)
- REQ-417 [always] The preview demo story is rebuilt on the v2 model: every demo flat costed through Flat cost, every demo booking through the new price step, with examples of: account ≤ ₹45 lakh at 1 %, account > ₹45 lakh at 5 %, the exact ₹45,00,000 edge, a GST rate set by hand, optional GST on maintenance on, optional GST on parking on, P5 mode ₹0, 0 / 1 / 2 parking, per-sq-ft and fixed lines, discount, cancellation + refund, a transfer, a waiver, cheques in hand, receipts by P5 mode and by bank. The nightly demo refresh (paused) resumes only when the seeder produces v2 data; medium and volume datasets are rebuilt on v2.
- REQ-418 [always] Admin offers "Start fresh — remove all bookings" for production: Super Admin only, automatic backup first, typed "DELETE ALL BOOKINGS", counts shown before, activity-log entry, never runs by itself.

### 3J-E Proof
- REQ-420 [always] A pricing test table proves the v2 model to the rupee for ≥ 30 cases incl. the owner's ₹92 lakh example (and its parking ₹4 L + other ₹1 L variant, and maintenance-GST-on variant), Account exactly ₹45,00,000 → 1 %, ₹45,00,001 → 5 %, P5 ₹0, every per-sq-ft ⇄ fixed pair, 0 / 1 / 2 parking, discount per sq ft and total, every optional GST on / off, GST set by hand, rounding.
- REQ-421 [always] Create booking p95 ≤ 259 ms and all 3I / 3IR gates hold; full suites 0 failed in both modes; tieout / connection matrix / integrity / db audit clean on the rebuilt demo, medium and volume; a UI-text scan finds 0 visible "cash" words (REQ-441).

## Quality requirements
```
Q-59  Tag: Money.PriceModel
      Scale: cases where any booking figure differs from the v2 money model by ≥ ₹1
      Meter: pricing test table (≥ 30 cases) + every booking on preview / medium / volume recomputed from its snapshot
      Must: 0
      Plan: 0
Q-60  Tag: Money.OneSource
      Scale: surfaces showing deal / agreement / P5 / account / GST figures differing from the booking snapshot
      Meter: tieout laws (Total before GST = P5 + Account; Agreement = Account + Total GST; Deal = P5 + Agreement; Σ P5 bills = P5; Σ Account bills + GST bills = Agreement) + connection matrix
      Must: 0
      Plan: 0
Q-61  Tag: UX.LockedMeansLocked
      Scale: locked lines that can be changed at booking by any route (UI or API)
      Meter: Playwright + API tamper tests
      Must: 0
      Plan: 0
Q-62  Tag: Perf.BookingCreate
      Scale: p95 ms create booking, Elite shape
      Meter: tools/perf_budget.py
      Must: ≤ 259
      Plan: ≤ 230
Q-63  Tag: Ops.StartFresh
      Scale: kept records lost by Start fresh
      Meter: counts before / after on a copy
      Must: 0
      Plan: 0
Q-68  Tag: UX.NoCashWord
      Scale: visible occurrences of "cash" (any case) in UI text, report titles / headers, exports, PDFs, messages
      Meter: source scan of user-facing strings + rendered-page / PDF / export text scan
      Must: 0
      Plan: 0
```

## Non-goals
TDS (Phase 6) · broker commission (Phase 7) · company scoping (Phase 4) · changing payment-plan templates · changing allocation order · renaming internal field names / stored values · deleting anything except bookings and their dependent records.
