# Phase A3: Flexible Inventory, the Building View, and Powerful Reports · Inventories (INV-1 … INV-5)

Version: phase-a3

## Goal
1. **Inventory becomes flexible.** Changing any flat's status is quick and safe:
   - one flat, many flats, a whole floor, a stack or a whole tower;
   - one rule set everywhere;
   - Booked and Sold stay protected by their bookings.
2. **A new way to see inventory: the Building View.** Each tower is drawn as a beautiful building facade: floors stacked, flats as windows in their status colour. A project skyline shows all towers side by side, and lenses switch between status, type, price, days unsold and facing. It is modern, classic, light and fast.
3. **Five Powerful Inventories reports (INV-1…5)** in Teal & pearl, on the same shell, rules and Royal exports as Financials and Customers.

Nothing that exists today breaks:
- the existing grid, FlatDrawer and Flats list keep working;
- the booking flow and its money logic are unchanged;
- Financials, Customers, Classic and Universal reports are unchanged.

## Owner words (2026-11-29, after Republish)
- "For the inventory, it is just to make it very flexible. I'm seeing that your inventory comes up in booking also. It is not as flexible to change the status of a particular flat. It should be very flexible."
- "Can you show a building? Can you imagine a new way of showing inventory? Something new, modern, classic, aesthetic, beautiful. The rest, you know better."
- "Build at least 20 reports … Do not rush. Plan deeply … small and perfect pockets … editing one pocket must not affect another … be very, very sensitive to what we have already built … the world's lightest, most efficient, most powerful, ultra-capable platform."

## Facts found in the code (2026-11-29)
- **Flat statuses** (`services/inventory.py:11`): Available, Hold, Blocked, Booked, Sold, Not for sale.
  - Manual today: Available, Hold, Blocked (`routers/flats.py:31`).
  - Booked is set by a booking. A cancellation resets the flat to Available.
  - "Landowner" is an allocation category (`LANDOWNER`, not bookable), not a status.
- **Today's paths and their rules differ:**
  - `PATCH /flats/{id}/status`: strict, no version check.
  - `POST /inventory/bulk` (≤ 500): hold, extend, release, block, unblock, set_category and set_display. It is version-filtered.
  - `POST /blocks/{id}/bulk-status`.
- **Friction:**
  - Hold → Blocked needs a release first.
  - "Not for sale" has no manual setter.
  - A hold expiry is mandatory, with no default.
  - Another person's hold can't be released.
  - The booking wizard (`components/booking/UnitGrid.jsx`) can only pick Available flats, or flats held for this customer or RM.
- **Holds:** `flat.hold {reason_id, for_customer_id, for_user_id, note, expires_at, created_by, created_at}`. The 15-minute sweep auto-releases expired holds. Hold reasons come from the `hold_reasons` master.
- **Display masking:** `display_state` / `display_override`, plus permission `inventory.real_status.view`.
- **Towers:** `blocks.floors`, `floor_start`, `skip_floors`, `refuge_floors`, `podium_floors`, `flats_per_floor`, `floor_plans`. Flats carry `floor`, `floor_label` and `position`. `GET /blocks/{id}/grid` returns floors plus flats.
- **Flat attributes:** `flat_type_code` (BHK via `flat_types`), `saleable_sqft`, `facing`, `is_corner`, `price_paise`, `price_breakup`, `price_source`, `status_changed_at`, `created_at`.
  - Rate cards are versioned at card level. There is no price history per flat.
- **Parking:** `db.parking_slots` (Available / Allotted / Blocked / Attached), with a `flat_id` link.

## Functional requirements

### The Building View
- REQ-831 [always] The Building View shall draw each tower as an elevation:
  - floors are stacked from the lowest unit floor at the bottom to the top floor;
  - each flat is a window tile placed by floor and position, filled with its status colour and showing its flat number;
  - podium, refuge and skipped floors are drawn as slim labelled bands, so the building reads true;
  - there is a roof crown with the tower name and a ground plinth with the tower's counts.
  - (interpreted)
- REQ-832 [always] The project skyline shall show every tower of a project side by side, with heights in proportion to their floors. Each tower shows its available, hold, booked and sold counts. Tapping a tower opens its elevation.
- REQ-833 [always] Five lenses shall recolour the tiles:
  - Status (the default);
  - Type (BHK);
  - Price (₹ per sq ft heat, shown only to users allowed to see prices);
  - Days unsold;
  - Facing.
  - The legend chips show counts. Tapping a chip highlights only those flats.
  - Meaning colours stay fixed: Available, Hold, Booked, Sold, Blocked, Not for sale and Landowner each have their own colour plus a glyph, so meaning never depends on colour alone.
- REQ-834 [event] When the user taps a flat, a flat card shall open with:
  - number, tower, floor, type, saleable area, facing, corner;
  - list price (if permitted);
  - status;
  - hold or block details (by, for, since, expires, reason);
  - the booking link if booked;
  - the actions the user is allowed.
- REQ-835 [always] The Building View shall be available:
  - at a new route `/inventory/building`, with a project picker and a nav entry "Building view";
  - as a "Building | Grid" toggle on the project Inventory tab;
  - as the hero of INV-1.
  - The existing grid, FlatDrawer and Flats list stay exactly as they are.
- REQ-836 [always] Users without `inventory.real_status.view` shall see the masked display state, as they do today.
- REQ-837 [always] On a phone (390 px) the view shows one tower at a time:
  - swipe to move between towers;
  - sticky floor labels;
  - tiles at least 28 px;
  - the tower canvas may pan sideways inside itself, but the page never scrolls sideways.

### Flexible status changes
- REQ-838 [always] One "Change status" panel shall work on:
  - one flat;
  - a multi-selection (tap to add, or drag across tiles);
  - a whole floor (tap the floor label);
  - a whole stack (the same position on every floor);
  - a whole tower.
  - It is reachable from the Building View, the project Inventory grid and the Flats list.
- REQ-839 [always] The manual statuses Available, Hold, Blocked and Not for sale shall change to any other of them in one step, through ONE server rule set used by every path. The paths are the single-flat status endpoint, the inventory bulk endpoint, the tower bulk endpoint and the new panel.
  - Examples: Hold → Blocked, Blocked → Hold, Available → Not for sale, Not for sale → Available, Hold → Not for sale.
  - Old request shapes keep working.
- REQ-840 [always] Hold shall need an expiry:
  - quick presets of 1, 3, 7 (default), 15 and 30 days, or a custom date;
  - a reason from the Hold reasons master, or "Other" with a typed note;
  - an optional "for customer" or "for sales person".
  - Blocked and Not for sale need a reason, from the master or a typed note.
  - Extending a hold is the same panel with a new expiry.
- REQ-841 [unwanted] If a flat is Booked or Sold, then the panel shall not change it. Its card says "Booked under BK-… — open the booking to cancel or transfer", with a link. In a multi-selection those flats are skipped and listed.
- REQ-842 [always] A user with the new permission `inventory.hold.release_any` may release or change a hold placed by someone else, with a reason. Other users may change only their own holds. The default grant is Owner and Super Admin, and the Owner can grant it to other roles in Roles.
- REQ-843 [unwanted] If a flat changed after the user loaded it (version mismatch, or someone booked it), then that flat shall be skipped and reported as "changed by someone — refresh". The rest proceed. The result shows "N changed, M skipped" with reasons.
- REQ-844 [event] When a change completes, the system shall offer "Undo" for 15 seconds. Undo restores the previous status, hold and block for each flat not touched since.
- REQ-845 [always] Every change shall be audited with the existing flat events, plus one batch id for a multi-flat change. The flat history shows it.
- REQ-846 [always] In the booking wizard's flat picker, a flat that is not bookable but not booked (held by someone else, Blocked, Not for sale) shall show its status and holder. A user with the permission can open the same "Change status" panel from there. Once released, the flat can be picked at once.
  - An Available flat offers "Hold for this customer".
  - The wizard's booking, pricing and money logic do not change. (interpreted, from "inventory comes up in booking also")
- REQ-847 [always] The hold-expiry sweep, the 24-hour warning, display masking and landowner category behaviour shall stay as today.

### INV reports (Teal & pearl), per `reports_plan_v3.md` §3 INVENTORIES
- REQ-848 [always] **INV-1 Flat Status Board.**
  - Tabs: Overview · Building · Towers · Flats · Insights.
  - Cubes: Total · Available · Hold · Booked · Sold · Blocked · Not for sale · Landowner.
  - The hero is the Building View.
  - Supporting: a status donut, and tower × status counts and %.
  - Counts equal the classic inventory-status report.
- REQ-849 [always] **INV-2 Unsold Stock & Price List.**
  - Tabs: Overview · By tower · By type & floor · Price list · Insights.
  - Cubes: Unsold units · sq ft · Value at list price · Average ₹/sq ft · Average days unsold.
  - Value bars by project, tower, BHK, floor band and facing.
  - A days-unsold distribution.
  - A price-list table with the price breakdown.
  - Days unsold = days since the flat last became Available (`status_changed_at`), else since `created_at`. This definition is shown in Definitions.
  - Figures equal the classic price-list report.
- REQ-850 [always] **INV-3 Flat-type Mix & Rate Realisation.**
  - Tabs: Overview · Types · Realised vs list · Table · Insights.
  - Cubes: Types · Sold % per type · Average realised ₹/sq ft · Average discount.
  - Grouped bars of sold vs unsold per type.
  - Realised vs list rate per type.
  - Figures equal the classic realised-rate report.
- REQ-851 [always] **INV-4 Holds, Blocks & Landowner Units.**
  - Tabs: Overview · Holds · Blocked & Not for sale · Landowner · Timeline.
  - Cubes: On hold · Expiring in 7 days · Blocked · Not for sale · Landowner.
  - A hold-expiry timeline, hold reason bars, and a table of flat, held by, for, since, expires and reason.
  - Figures equal the classic hold-register and landowner reports.
  - Rows can open the "Change status" panel if the user is permitted.
- REQ-852 [always] **INV-5 Parking & Add-ons.**
  - Tabs: Overview · By type · By tower · Slots · Add-ons.
  - Cubes: Slots · Allotted · Free · Blocked · Value.
  - Bars by parking type (allotted vs free), and parking per tower.
  - A slot table: slot, type, tower, allotted to (flat or booking), value.
  - Add-ons lists the booked other charges (count and ₹) only if that data exists. Otherwise it says plainly "No add-ons recorded".
  - Figures equal the classic parking report.
- REQ-853 [always] All A1 shell rules apply unchanged (REQ-744…757, 765…768), plus the A2 rules REQ-771/772 (per-report permissions) and REQ-776 (rows open the flat, booking or customer).
  - Each INV report needs the permission of the classic report it replaces.
- REQ-854 [unwanted] For a user without P5 permission, any figure derived from a booking's total deal shall be hidden, with no P5 word in its place. This covers realised rate, discount on the deal and ₹ booked. List prices of unsold flats stay visible to users who may see prices today.
- REQ-855 [always] The Reports hub and the Powerful landing shall gain an "Inventories" group of royal bookmark cards (Teal & pearl), with related photos from the RC photo set:
  - INV-1 tower;
  - INV-2 price tag;
  - INV-3 keys;
  - INV-4 hourglass;
  - INV-5 parking.
  - Live headlines: INV-1 "Available N" and INV-2 "Unsold ₹". The others show names.
  - The headlines endpoint and all its rules (RC) apply.

## Quality requirements
```
Q-146  Tag: Speed.BuildingView
       Scale: p95 ms to a fully drawn tower elevation (≈ 30 floors × 8 flats) and to a project skyline (all towers), phone profile, volume DB
       Meter: lab phone profile (Fast 4G, 4× CPU), 30 trials
       Must: ≤ 1200 tower / ≤ 1800 skyline
       Plan: ≤ 600 / ≤ 900
Q-147  Tag: Weight.BuildingView
       Scale: extra gzip JS + CSS for the Building View (lazy chunk)
       Meter: production build diff
       Must: ≤ 40 KB
       Plan: ≤ 25 KB, pure SVG/CSS, no new library
Q-148  Tag: Speed.StatusChange
       Scale: p95 ms of a status change for 1 flat and for 200 flats
       Meter: API timing, 30 trials
       Must: ≤ 500 / ≤ 4000
       Plan: ≤ 250 / ≤ 2000
Q-149  Tag: Safety.Inventory
       Scale: wrong outcomes in the race drill: 20 parallel status changes + 10 parallel bookings on the same 30 flats (a booked flat changed by the panel, a lost update, a missing audit row)
       Meter: automated drill, standalone + replica mode
       Must: 0
Q-150  Tag: Regression.Booking
       Scale: differences in booking-wizard behaviour and money outcomes (agreement value, Account amount, ledger entries, audit) before vs after A3
       Meter: existing booking suites + the R2 race drill + harness
       Must: 0
Q-151  Tag: Money.TieOut / Regression.Reports
       Scale: differences between INV figures and the classic reports they merge; FIN/CUS golden differences
       Meter: automated tie-out + FIN/CUS golden
       Must: 0
Q-152  Tag: Privacy.P5
       Scale: P5 values, counts or labels in INV outputs for a user without P5 permission
       Meter: the leak scan, extended to INV
       Must: 0
```
