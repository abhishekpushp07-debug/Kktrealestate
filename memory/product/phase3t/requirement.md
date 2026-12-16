# Phase 3T: Simple flat types, saleable area everywhere, rate × area = lump sum

Version: phase-3t

## Goal
The owner sets up a flat type with only its name, BHK and saleable area, plus an optional rate. Every flat made from it carries that area, and the booking always shows it. Wherever a rate and an area meet, the lump sum is calculated instantly, and it is the same on screen and on the server. Existing data and every existing figure stay exactly as they are.

## Owner words (2026-11-25, from billpe.com)
- "In booking why saleable area is not coming up even though flat is added."
- "Flat templates / floor templates are bit complicated. Make it simpler — flats should ask only and only saleable area, not each room area."
- "When I enter rate and saleable area then why doesn't it multiply to get the lumpsum rate."
- Golden rule: "be sensitive to what we have built … work in small pockets".

## Root cause (code read, explore 2026-11-25)
- `services/flat_generation.build_flat` (~line 131) takes the flat's area only from the flat type's legacy SUPER_BUILTUP area row. It ignores `default_saleable_sqft`, which is the "Default saleable area" field in the form. So a type entered the simple way produces flats with `saleable_sqft = None`.
- `routers/flat_cost.py:196` (`type_saleable_sqft`) has the same gap. Because of it, the booking's "Use the flat type's saleable area" button never appears.
- `routers/master.py` `FlatTypeIn` requires at least 1 room with dimensions (`rooms min_length=1`). That is why the form feels heavy.
- On the flat type form, base rate and base price are two separate inputs. Base price is never filled from rate × saleable area.
- The booking wizard reads `saleable_sqft` correctly (BookingWizard.jsx:287). It shows blank only because the flat has no area.

## Functional requirements

### Flat type form
- REQ-692 [always] The flat type form shall show only these main fields: Name, BHK, Saleable area (sq ft), and the price choice ("Rate per sq ft" or "Fixed amount", optional).
- REQ-693 [always] The flat type code shall fill in automatically from the name when left empty, and stay editable. (interpreted)
- REQ-694 [always] Room sizes and the carpet / built-up areas shall sit in a collapsed "More details (optional)" section with no required field inside. (interpreted)
- REQ-695 [always] The server shall accept a flat type with no rooms.
- REQ-696 [unwanted] If Saleable area is empty or ≤ 0 on save, then the system shall block the save and show "Enter the saleable area (sq ft)".
- REQ-697 [event] When a rate per sq ft and a saleable area are both entered, the form shall at once show "Lump sum ₹X (rate × saleable area)" in whole rupees.
- REQ-698 [optional] Where "Fixed amount" is chosen, the form shall show "≈ ₹Y per sq ft" for information only.
- REQ-699 [event] When an older flat type that has a super built-up area but no saleable area is opened, the form shall show that value in Saleable area. (no failure mode)
- REQ-700 [unwanted] If an older flat type's saved base price differs from rate × saleable area, then the form shall show "Saved price ₹A differs from rate × area ₹B. Saving will use ₹B." before the save.
- REQ-701 [event] When a flat type's saleable area or rate is changed and saved, the system shall leave every existing flat and booking unchanged. It shall show "Existing flats keep their area and price. New flats will use <area> sq ft." (interpreted)
- REQ-702 [always] Rooms, areas and other data already saved on older flat types shall be kept unchanged when they are opened and saved.

### Floor templates and flats
- REQ-703 [always] Every flat generated from a floor template, or with a new tower, shall get its flat type's saleable area. The value is read from Saleable area first, then from the old super built-up area.
- REQ-704 [always] The floor template screen shall show each flat type's saleable area beside it, plus a live summary "N flats · X sq ft total".
- REQ-705 [always] The floor template screen shall add flats as a flat type plus a count in one step (for example "Add 4 × 2BHK"), with facing and corner under "More". (interpreted)
- REQ-706 [always] Masters shall offer one place to create floor templates. Before any second entry point is hidden, the builder shall confirm that both write the same records. (interpreted)
- REQ-707 [event] When an Owner, Super Admin or Project Admin presses "Fill missing saleable areas" on a tower, the system shall first show "N flats will get their area from their flat type · M booked flats skipped · K flats have a type with no area".
- REQ-708 [event] When that preview is confirmed, the system shall fill only the unbooked flats with no area, and write one audit entry.
- REQ-709 [unwanted] If a flat is booked or sold, then the system shall never change its saleable area through a fill action or a flat type change.
- REQ-710 [always] An unbooked flat's saleable area shall be editable on the flat's own row or detail screen.

### Booking
- REQ-711 [always] The booking wizard shall show the selected flat's area as "<area> sq ft saleable" on the flat pick, the price step and the summary.
- REQ-712 [unwanted] If the flat has no saleable area but its type has one, then the booking shall show "This flat has no saleable area yet" and a one-click "Use <area> sq ft from flat type <name>" button.
- REQ-713 [unwanted] If neither the flat nor its type has an area, then the booking shall ask for "Saleable area (sq ft)" and save it to the flat before pricing.

### Rate × area = lump sum, everywhere
- REQ-714 [always] Wherever a rate per sq ft and a saleable area appear together, the screen shall show the lump sum (rate × area) live, the moment either value changes. This covers the flat type form, Masters → Flat cost, the price set inside a booking, and the per-sq-ft parking / maintenance / other lines.
- REQ-715 [always] The lump sum shown on screen shall equal the amount the server saves, to the rupee, using the same rounding.
- REQ-716 [unwanted] If a rate is typed while the area is missing, then the line shall show "Add the saleable area to calculate" instead of ₹0.

### Safety (golden rule)
- REQ-717 [always] Existing bookings, bills, receipts, ledgers, deal values and flat prices shall stay unchanged. Proof: truth harness 0 differences, tie-out 0, oldmodel 8/8, Q-96 identical, full suite with 0 new failures, CI build clean.
- REQ-718 [always] Nothing shall run automatically at startup that changes flats or flat types on the live database. (interpreted)

### Orchestrator decisions 2026-11-25 (new or unbooked flats only)
- REQ-719 [event] When a tower is generated with "fill rate from the flat type" ticked and the type uses Fixed amount, the system shall give each generated flat that fixed amount as its flat price.
- REQ-720 [event] When flats are priced from type defaults, whether by generation or by "Apply type defaults", the system shall create the flat-cost record (flat line only), so that the booking shows the price instead of "price not set".
- REQ-721 [unwanted] If a flat already has a flat-cost record, or is booked or sold, then the system shall leave it unchanged and report "N booked flats skipped".
- Confirmed: when an older type is saved in rate mode, its stale saved price is cleared, and only future flats use rate × area (REQ-700).
- Superseded (builder): JRN-341 step 1 (rooms are now optional) and the JRN-339 no-area message.

## Quality requirements
```
Q-115  Tag: Setup.Learnability
       Scale: minutes for a first-time user, unaided, to create a flat type and a floor template with 4 flats from empty
       Meter: tester browser run, timed, 1 trial on desktop + 1 on 390 px phone
       Must: ≤ 3 (estimate)
       Plan: ≤ 1.5
Q-116  Tag: Data.AreaCarried
       Scale: count of generated flats with no saleable area whose flat type has one
       Meter: test creating towers from templates with types entered the new way and the old way
       Must: 0
       Plan: 0
Q-117  Tag: Money.LumpSumParity
       Scale: count of mismatches between the on-screen lump sum and the server-saved amount over 50 rate × area pairs (including decimals, e.g. 1,234.56 sq ft × ₹4,567.89)
       Meter: automated test, frontend function vs backend price_model
       Must: 0
       Plan: 0
Q-118  Tag: Money.NoRegression
       Scale: truth-harness differences on the 302 golden responses + tie-out failures
       Meter: tools/golden.sh, tie-out, oldmodel, Q-96 --stable
       Must: 0
       Plan: 0
Q-119  Tag: Device.Phone
       Scale: screens with horizontal scroll at 390 px (flat type form, floor template, booking price step, tower fill preview)
       Meter: tester browser at 390 px
       Must: 0
       Plan: 0
Q-120  Tag: Speed.Forms
       Scale: ms from a keystroke in rate/area to the lump sum updating
       Meter: browser timing, 4× CPU
       Must: ≤ 100
       Plan: ≤ 30
```
