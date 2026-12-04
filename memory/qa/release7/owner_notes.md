# Release 7: notes for the owner (plain words)

## What is new for KKT
1. **Booking numbers have no gaps.** A booking number is taken only once the booking is really saved and the flat is really KKT's to sell. If two people try the same flat at once, or a save fails, no number is used up.
   - Existing booking numbers are not touched. The next booking simply continues from the last number.
2. **Site Reports (SitePe) button.**
   - **Who sees it:** at first, only the Owner and the Super Admin see the new "Site Reports" item in the left menu (after Reports) and the "Site Reports" card on the Reports page.
   - **Until SitePe is connected:** pressing it shows "Site Reports is not connected yet. Ask the Owner to connect SitePe." Settings → Site Reports (SitePe) shows "Not connected".
   - **Other companies on BillPe** never see any of it.
   - **Giving staff access:** in Roles → (a role) → "Site Reports (SitePe)", choose No access, All reports, or tick single reports. Every role starts at No access, and every change is written to Global History.
   - **Naming:** SitePe's cash day book is shown in BillPe as "P5 Day Book (SitePe)". SitePe's own page keeps its own name.
   - **Where it opens:** on billpe.com the reports open inside BillPe, with a slim bar (Back / Open in new tab / Reload). On any other address they open in a new tab.
3. **The nightly demo refresh can never run on billpe.com**, whatever its setting says. Nothing changes for KKT's data.
4. **Owner-app guide** (documents only, no new screen): `docs/owner-app/`.

## How to connect SitePe later (when SitePe gives you the key)
1. In SitePe: Settings → Client Portal → copy the website key (it starts with `spk_`).
2. In Emergent: open this app → Secrets → add `SITEPE_CLIENT_KEY` with that key (the live slot).
   - Only if SitePe asks for a different address, also add `SITEPE_BASE_URL`. The default is `https://sitepe.app`.
3. Republish.
4. In BillPe: Settings → Site Reports (SitePe) → **Check connection**. It should say "Connected" and "N reports On for KKT".

No new setting is needed to publish Release 7. Without the key, Site Reports simply says "not connected yet" and never calls SitePe.

## 3 checks right after publishing
1. **Health:** open `https://billpe.com/api/health`. It should show `"status":"ok"` and the Release-7 build.
2. **Site Reports, as the Owner:** the menu item and the Reports card are there. Pressing it says "not connected yet" (until the key). Settings shows "Not connected".
   - As a normal staff login, there is no Site Reports item.
3. **Bookings:** note the last booking number, save the next real booking, then save another.
   - The first one may jump once. Before Release 7, refused saves used up numbers. In the live-like copy the highest booking is BK-2627-3293, but the next one will be BK-2627-3375.
   - After that, every new booking must be exactly +1, with no gaps.
   - Old booking numbers stay exactly as they were.
