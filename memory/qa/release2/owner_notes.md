# Release-2 notes for the owner (Phase A3 Inventories)

## New
- **Building view** (Projects → Building view, and a Building | Grid toggle on a project's Inventory tab). Each tower is drawn floor by floor; every flat is coloured by status, and also by type, ₹/sq ft, days unsold or facing. Pick flats, a floor, a stack or a whole tower, then use **Change status**. Undo is available for 15 seconds.
- **Any manual status to any other manual status** (Available, Hold, Blocked, Not for sale), in one step, from every screen. Booked and Sold flats are never changed by this. A hold always needs an expiry and a reason.
- **New permission "Change anyone's hold"** (`inventory.hold.release_any`). Owner and Super Admin have it by default. Other users can change only their own holds.
- **Booking wizard**: held, blocked and not-for-sale flats now show in the picker with their status and who holds them. Users with the right permission can release one there and book it at once. Available flats offer "Hold for this customer". Pricing is unchanged.
- **Powerful Inventories** INV-1 to INV-5 (Teal & pearl): Flat Status Board, Unsold Stock & Price List, Flat-type Mix & Rate Realisation, Holds/Blocks & Landowner Units, Parking & Add-ons. Every figure ties to the classic report it replaces. Account-only users never see deal-based rates, discounts or booked value.

## Intentional correction: inventory totals now count "Not for sale" flats
- **What changes:** every total that counts flats now also counts flats marked Not for sale:
  - the inventory total on **Home (dashboard)**;
  - the inventory block on a **project's page**;
  - the classic **Inventory report**: its total and a new "Not for sale" column.
  Before, a Not-for-sale flat was missing from these totals, so they could add up to less than the real number of flats.
- **Why:** A3 makes "Not for sale" a normal status that any screen can set. Leaving such flats out would make the totals disagree with the flat list and with the new reports.
- **Live today:** no change. In the released code (phase-release-1), no screen, bulk action or import can set a flat to Not for sale. The status screen allows only Available, Hold and Blocked, and imports only add Available flats. So live has no Not-for-sale flats unless someone edited the database directly, and live totals stay the same after publishing. They will change only when someone first marks a flat Not for sale.
