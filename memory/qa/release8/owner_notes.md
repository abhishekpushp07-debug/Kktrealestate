# Release 8: notes for the owner (plain words)

## What is new for KKT
1. **Owner app (हिंदू), server side.** BillPe can now feed a phone app for the Owner: the 5 money reports (FIN-1, FIN-2, FIN-3, INV-1, PRJ-1) and a Home with headline cards.
   - **The phone app itself is not built yet.** Only the website side is ready: the link, the approval, the reports and the safety locks.
   - **Who sees it:** only the Owner and the Super Admin of KKT see the new **Settings → Owner app** card.
   - **Other companies on BillPe** see nothing of it: no card, no role row, no words. Their app links answer "not found".
   - **Roles:** there is one new permission, under **Owner app (हिंदू) → Owner app phone → Link**. Only the Owner / Super Admin have it at first.
2. **History "around" is fixed.** In Global History → open a row → the **"Same person ±30 min"** tab now always includes the row you clicked.
   - It shows up to 150 rows before and 150 after.
   - For **Signed in / Signed out / failed sign-in** rows it shows that person's changes and their own sign-ins.
   - For an unknown person (for example, a wrong email at sign-in) it shows only that one row.
3. **Home and reports refresh faster after a booking.** The background refresh is quicker.
4. **Booking numbers** stay gapless, the same as Release 7. Nothing old is renumbered.
5. **Behind the scenes:**
   - The owner-app phones get their own small, fair lane, so a busy or broken phone can never slow the website down.
   - Some test fixes were made.
   - There are new rule files for the builders (AGENTS.md / CLAUDE.md).

## Republish — NEVER Replace
- In Emergent, use **Republish** (update the same live app).
- **Never use "Replace"**. Replace makes a new, empty deployment, and your live data would not be there.
- No new setting or secret is needed to publish Release 8.

## 3 checks right after publishing
1. **Health:** open `https://billpe.com/api/health`. It must show `"status":"ok"` and the Release-8 build.
2. **History:** open Global History, open any **Signed in** row, then the **"Same person ±30 min"** tab. The list must show that same row. It must not be empty.
3. **Settings, as the Owner:** the **Owner app (हिंदू)** card is there. "Pending requests" and "Linked phones" both say "None". Settings → Site Reports (SitePe) still says **"Not connected"**.
   - Log in as a normal staff member: there is no Owner app card.

## How the Owner links his phone on live (when the app is ready)
1. **Give yourself a staff login once:**
   - On the website go to Users, open your own name, and fill in **Phone**. Save.
   - Press **Set PIN** and choose a 6-digit PIN.
   - Your company code is **KK0001**.
2. **On the phone:**
   - Open the app and tap **"Link this phone"**.
   - Type company code + your phone number + your PIN.
   - It will say: waiting for the Owner to approve.
3. **On the website:**
   - Go to **Settings → Owner app (हिंदू) → Pending requests** and press **Approve** on your phone's row.
   - Within a few seconds the phone opens.
4. **If a phone is lost:**
   - **Settings → Owner app (हिंदू) → Linked phones → Revoke** on that phone stops it at once.
   - On the phone, "Unlink this phone" does the same.

## Site Reports (SitePe) — no change
- It stays **"Not connected"** until the SitePe key is added.
- To connect it:
  1. Add `SITEPE_CLIENT_KEY` in Emergent → Secrets (live).
  2. **Republish**.
  3. In BillPe: Settings → Site Reports → **Check connection**.
