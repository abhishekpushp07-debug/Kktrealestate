# Release 6: what's new

**For KKT nothing visible changes, except a few fixes.** KKT's screens, figures, P5 rules, wording ("P5", "Roznamcha", "Counter") and PDFs read exactly as in Release 5: the KKT harness, the FIN golden (PDF text included) and the Q-96 money checksum show 0 differences.

## What is inside (for other companies, which production does not have yet)
- **Signed file links** (receipts, agreements, photos) now open for the company that created them, and never for another company. KKT's links already worked and still do.
- **The System Health request list** shows the kind of page that was opened (for example `/api/files/{file_id}/download`), never another record's number.
- **A company's own wording:** a company other than KKT sees plain English: "Cash" for P5, "Cash Day Book" for Roznamcha, "Cash desk" for Counter, and its own name instead of KKT. KKT keeps its classic words.
- **Cash band** (other companies only): on the booking and the receipt, a green / amber / red band shows how much of a booking's cash has been taken against the legal limit. It warns and never blocks.
- **"Include cash component in agreement value?"** (other companies only): asked once per booking that has a cash part.

## What happens when you publish
- The app boots as normal. It does **not** label or lock anything again: that was done once by Release 5, and the company guard stays switched on.
- The only data written at the first boot is the permission list noting the two new pages (the cash band and the bookings setting). No booking, receipt, customer or amount is touched.

## After publishing: three checks (5 minutes)
1. **Settings → System Health → Company guard:** green, "all collections locked", with a recent last-check time.
2. **Home and one booking:** paid, balance and the last receipt are the same as before publishing. The Roznamcha page still says "roznamcha.".
3. **Sign-in page:** there is no "Create a company" link, and opening `/signup` directly says sign-up is not available.

## Turning company sign-up ON (only when you decide to launch it)
Company sign-up stays **off** on production until you switch it on. To switch it on:
1. In the Emergent app, open the app's **Secrets / Environment** (live slot) and set **`COMPANY_SIGNUP_ENABLED`** to **`on`**.
2. Press **Republish**. The setting is read when the app starts, so it takes effect only after the republish.
3. **Check after the republish:**
   - The sign-in page shows "Create a company", and `/signup` opens the form.
   - Create one test company with an e-mail you own. The code arrives by e-mail, and the new company opens with its own empty Home in plain English ("Cash", "Cash Day Book").
   - Sign in as KKT again: KKT's Home, figures and words are unchanged, and the new company does not appear anywhere in KKT.
   - The Platform console (`/platform`, only for you) lists the new company, where you can suspend it or reset its Owner's PIN.
- **To switch it off again:** set `COMPANY_SIGNUP_ENABLED` back to `off` (or remove it) and Republish. Companies already created stay and keep working; only new sign-ups stop.

## Rollback rule (unchanged)
- If something looks wrong, tell me first. The company guard can be set to "observe" from System Health in seconds, without changing any data.
- Do not restore an old backup over a newer database to undo a release.
