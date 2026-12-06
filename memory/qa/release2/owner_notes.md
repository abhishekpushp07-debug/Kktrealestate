# Release-2 notes for the owner

Release-2 is Phases A3 (Inventories), A4 (Projects), A5 (Inquiries) and A6 (Sales & Bookings), on top of release-1.

## What this publish brings
- **Building view** (Projects → Building view, and a Building | Grid toggle on a project's Inventory tab). Each tower is drawn floor by floor, with every flat coloured by status. You can also colour by type, ₹/sq ft, days unsold or facing. Pick flats, a floor, a stack or a whole tower, then use **Change status**.
- **Any manual status can change to any other**, in one step, on every screen: Available, Hold, Blocked and Not for sale. Booked and Sold flats are never changed this way. A hold always needs an expiry and a reason.
- **New permission "Change anyone's hold"** (`inventory.hold.release_any`). Owner (Super Admin) and Admin get it by default. Everyone else can change only their own holds.
- **Booking wizard**: held, blocked and not-for-sale flats now show in the picker, with their status and who holds them. A user with the permission can release a flat there and book it straight away. Available flats offer "Hold for this customer". Pricing is unchanged.
- **New Powerful reports.** Each figure ties to the classic report it replaces:
  - **Inventories** INV-1…5 (Teal & pearl): flat status, unsold stock and price list, type mix and rate realisation, holds/blocks/landowner units, parking and add-ons.
  - **Projects** PRJ-1…5: project statement, construction vs plan (it names the cancelled-booking stage bills that the classic report also counts), outstanding, and project and tower views.
  - **Inquiries** ENQ-1…5 (Topaz & champagne): lead pipeline (by stated budgets), follow-ups late or on time, site visits and conversion, lost reasons, and owner performance.
  - **Sales & Bookings** SAL-1…5 (Rose & gold): bookings, sales velocity, price changes and the rate-card timeline ("recorded by", not "approved by"), sales-person performance, and booking health.
- **Account-only users** (no P5 permission) see only the Account share. They never see deal-based rates, discounts, list value or P5 words, on screen or in PDF/Excel. Phone numbers show only where the classic lead register already shows them.

## Fixed in this publish: "storage not configured" right after a restart
- **What happened (rare, live):** in about the first second after the server restarted, a customer opening a file in the portal could get "Storage unavailable — try again" (storage not configured). Opening it again a moment later worked.
- **Why:** on startup the server checks its own web address. That check can run before the server is accepting requests, so it fails. The failure then made the server wait a short while before checking again, and a portal file open in that window was refused.
- **Now:** a check that fails before the server has answered any request counts as "not checked yet". The first real staff, portal or file-link request checks again at once and the file opens. Nothing else about storage changes.

## Intentional correction: flat totals now count "Not for sale" flats
- **What changes:** every total that counts flats now also counts flats marked Not for sale:
  - the inventory total on **Home**;
  - the inventory block on a **project's page**;
  - the classic **Inventory report**, which shows it in its total and in a new "Not for sale" column.
- **Why:** Not for sale is now a normal status that any screen can set. Leaving those flats out would make the totals smaller than the flat list and the new reports.
- **Live today:** nothing moves. The released code cannot set a flat to Not for sale, so live has none, unless someone edited the database by hand. Totals change only once someone marks a flat Not for sale after this publish, and then they go up by exactly that number.

## What to check after Republish (5 minutes)
1. **Home and one project page:** the flat totals match what you saw before publishing.
2. **Roles → Admin and Owner:** "Change anyone's hold" is now ticked. Every other role and tick is the same as before.
3. **Building view of one tower:** put one Available flat on Hold (with expiry and reason), then set it back to Available.
4. **Reports → Powerful:** open one report each from Inventories, Projects, Inquiries and Sales & Bookings. The headline figure should match the classic report you know, and a PDF should download.
5. **Booking wizard:** a held flat shows with its holder. Do not complete a test booking on live.

## Known deviations (accepted, not bugs)
- **PRJ-1 cold opening: 320 ms.** The first PRJ-1 opened right after a data change takes p95 320 ms on the 1,500-booking volume copy, against a 300 ms target. Opened after Finance or Inventory reports (the usual order) it takes about 246 ms, and warm it takes about 10 ms.
- **SAL-2 "units per month" uses 6 months.** The brief asked for a 12-month average. The classic sales-velocity report divides the last 6 months by 6, so SAL-2 does the same to tie, and it says "last 6 months ÷ 6" on the screen.
- **Plan targets missed (Must targets all met):**
  - Building skyline loads in 1.48 s (Must ≤ 1.8 s met; Plan ≤ 0.9 s missed);
  - cold report openings above the Plan 150 ms: ENQ-1 and ENQ-5, SAL-1, SAL-2, SAL-4 and SAL-5. All stay under the Must 300 ms, and warm openings are fast.
