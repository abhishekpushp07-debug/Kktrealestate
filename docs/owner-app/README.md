# हिंदू: the owner app (guide for the App Agent)

**हिंदू** (Hindu) is the Android owner app for KKT's ERP. It is a **read-only window** on the website's reports for the Owner and the partners, and it never adds, edits or deletes anything.

- **Every report** with its 10 points is in [`REPORTS.md`](REPORTS.md).
- **The machine-readable contract**, with one sample answer per report, is [`contract.json`](contract.json).
- **What is live (OA2 + OA3a):** `POST /link` (ask), `GET /link` (poll), `POST /unlink`, `GET /lock-state`, `GET /me`, `GET /catalog`, `GET /reports/{id}` for **FIN-1, FIN-2, FIN-3, INV-1, PRJ-1, CUS-1, SAL-1, UNI-BOOK, CASH-DAY and HISTORY**, `GET /health` and `POST /unlock` (see §12). Every other report answers `404 REPORT_NOT_FOUND` until its pocket (OA3a: CUS-1; OA3b: the rest) and is not in the catalog. Build those against the contract and its samples.

## 1. Name and look
- **Name:** हिंदू (launcher label "हिंदू"). Package suggestion: `in.kkt.hindu`.
- **Look:**
  - The opening screen is calm and devotional.
  - Inside, the app is clean and businesslike: white or deep-navy cards, ₹ with Indian grouping (₹1,27,91,781), large readable figures.
- **Words:** English labels inside (the website's words). The opening screen carries only "श्री राम दरबार".

## 2. Opening screen (every time the app opens)
- **Title:** "श्री राम दरबार", centred near the top. Nothing else is written: no logo, no company name, no "PIN" label.
- **Photos:** 20 swipeable, full-bleed, aesthetic devotional photos with soft dots below. They never auto-advance while a finger is down.
  - Ram Darbar, Hanuman ji, Shiv ji, Shiv Parivar, Maa Durga, Krishna ji, Radha Krishna, Kali Maa, Brahma-Vishnu-Mahesh.
  - Ganesh ji, Maa Lakshmi, Maa Saraswati, Sita-Ram, Ram Lalla, Vishnu ji (Shesh-shayi), Maa Parvati, Kartikeya ji, Maa Annapurna, Surya Dev and a temple aarti scene.
  - **Use royalty-free or generated images only; never copyrighted photos.** Bundle them in the app at about 1080 × 1920, WebP, ≤ 250 KB each.
- **Hidden PIN:** there is **no visible box and no keypad**.
  - An invisible focused input means tapping anywhere brings the phone keyboard up.
  - Typed digits show nothing: no dots, no vibration.
  - **Right PIN:** Home opens at once.
  - **Wrong PIN:** nothing visible changes. The digits are cleared silently after 4–6 digits or 3 s without typing.
  - **After 5 wrong tries:** all typing is silently ignored for **15 minutes**. The screen looks exactly the same. A right PIN resets the count.
  - The company code is **never** asked here.
- **Not linked yet:** the same Darbar screen, plus one small "Link this phone" text button at the bottom.

## 3. Inside the app (after the right PIN)
- **Home:** company name, "as of" date and time, and ten headline cards. Tapping a card opens its report.
  - Balance due (FIN-1), Received this month (FIN-2), Overdue (FIN-3), Customers to call now (CUS-3), Available flats (INV-1).
  - Unsold value (INV-2), Sold % (PRJ-1), Bookings this month (SAL-1), At risk (SAL-5).
  - P5 in hand today (CASH-DAY), shown only to a person with P5 rights.
- **Reports:** every report from the catalog, grouped by section (Financials, Customers, Inventories, Projects, Inquiries, Sales & Bookings, Books), with search.
- **One report screen:**
  - A filter bar ("Filters · all data", or chips for the active ones) and a level switch: Company / Project / Tower / Flat or Customer.
  - Totals first, then the lists in the website's order, paged ("load more").
  - The "as of" time and the **matches website ✓ / ✗** mark.
  - Drill rows (the rows behind a figure) are not in the app yet (OA-DR); the website has them.
- **Filters (REQ-1073):** every filter is a **multi-select over the full company-wide list**: projects, towers, flats, customers, staff, brokers, payment modes, statuses.
  - Picking projects narrows towers; picking towers narrows flats and customers.
  - Each filter has search, "Select all" and "Clear".
  - Dates: "as of" for position reports; "from – to" for period reports (FIN-2, FIN-4, Inquiries, day book, history).
  - The last filters per report are remembered on the phone.
- **Settings:** company name and code (read-only), linked phone name, "Change PIN" (asks the old PIN), app version, "Unlink this phone".
- **Pull to refresh** everywhere. The server caches answers ≤ 3 minutes.

## 4. Linking a phone (first time only)
1. On the Darbar screen tap "Link this phone".
2. Enter **company code + phone number + PIN**: the person's website staff login (an Owner, or a partner with their own PIN).
3. `POST /link` (with a `device_id` and a `device_name`) answers `pending` and a one-time `poll_secret`. The app shows "Waiting for the Owner to approve this phone on the website".
   - A wrong code, phone or PIN, or a person whose role lacks Owner app access, all get the same refusal. 5 wrong PINs lock that company + phone for 15 minutes (the website's own PIN lock).
   - More than 10 link requests a minute from one network → `429 SLOW_DOWN`; wait `Retry-After` seconds.
   - A request expires after 24 hours. A person has at most 3 waiting requests and 3 linked phones.
4. The Owner approves the phone on the website (Settings → Owner app → Pending → Approve).
   - The app polls `GET /link` with `Authorization: Bearer <poll_secret>` every 15 s while open. Pending → `401 LINK_PENDING`; rejected or expired → `401 LINK_REVOKED`.
   - The first poll after approval returns the **device key**, once. Keep it in the Android Keystore; it is never shown again. Send it as `Authorization: Bearer <device key>` on every call.
   - `GET /me` then answers the person's name, role and company.
5. From then on, the PIN typed on the Darbar screen is checked against the PIN set at linking. The app keeps only a salted hash, never the PIN.
- **Partners:** each partner links their own phone with their own login and PIN, and the Owner approves each one.
  - A partner sees exactly what their website rights allow. Without P5 rights there are no P5 figures at all.
- **One phone, one person:** linking a second person on the same phone replaces the first (after a confirm).

## 5. Unlink
- **From the app:** Settings → "Unlink this phone" → confirm → `POST /unlink`.
  - The app then **wipes everything**: token, cached answers, remembered filters and PIN hash.
  - It returns to the empty Darbar screen with only "Link this phone".
- **From the website:** the Owner can revoke a phone. On its next call the app gets `401 LINK_REVOKED` and wipes everything the same way, without saying why.
- **The key also ends at once** when the person's website account is deactivated, their role loses Owner app access, or the company is suspended. A website PIN change does not end it.

## 6. Emergency lock (EL)
- The app checks `GET /lock-state` on every open and refresh. A `409 LOCKED` answer counts too.
- Until EL is built, a valid key always gets `{"locked": false}`.
- **Locked:** a **plain white screen**, with no text, no Darbar and no way back until the lock is lifted on the website. Cached data stays encrypted and hidden.
- **Lifted:** the next open shows the Darbar screen again.

## 7. Offline
- Every report answer opened is cached (encrypted) with its "as of".
- Offline, the app shows only cached answers under a grey band: "Offline · as of 03 Dec 2026, 6:42 pm".
- A report never opened shows "Not available offline". Nothing is computed on the phone.

## 8. Privacy
- **Screenshots and recording:** `FLAG_SECURE` on every window after the PIN, and the preview in recent apps is hidden.
- **Notifications** carry no data: at most "हिंदू: new update available".
- **No analytics or crash SDK** may send report data off the phone.
- **Storage:** the token is kept in the Android Keystore; cached answers are encrypted with a Keystore key and wiped on unlink.

## 9. The rules (REQ-1075)
- **Read-only:** only GET report routes, plus link / unlock / unlink. No entry, edit or delete anywhere.
- **Same engine:** every report is built by the website's own engine on the server, so figures can never differ. `matches_website` is the engine's own tie-out.
- **P5 / Account-only** rules are exactly the website's, per linked person. An Account-only answer has no P5 key at all.
- **Company-scoped:** every answer is for the linked company only (the MC1 company guard).
- **Light:** paged lists, ≤ 100 KB per page; the server caches ≤ 3 minutes per company, person, report and filters.

## 10. Errors
| Answer | The app shows |
|---|---|
| 401 `LINK_PENDING` | "Waiting for the Owner to approve this phone" |
| 401 `LINK_REVOKED` | wipes everything, then shows the empty screen |
| 403 `NOT_ALLOWED` | the report is not listed for this person |
| 404 `REPORT_NOT_FOUND` | "This report is not available" and a catalog refresh |
| 409 `LOCKED` | plain white screen |
| 422 `BAD_FILTER` | "Some filters no longer exist — reset?" |
| 429 `SLOW_DOWN` | waits `Retry-After` seconds and retries silently |
| 5xx or offline | the cached answer with the offline band |

## 11. The owner's golden rules
1. **The app only shows; it never changes anything.** Every entry is made on the website.
2. **A figure in the app is the website's figure.** If ✗ ever shows, tell the office; do not use the number.
3. **Your PIN is yours.** Never share it. A partner links their own phone with their own PIN.
4. **Lost phone? Unlink it from the website at once.** Its data is wiped the next time it connects.
5. **In doubt, lock.** The emergency lock turns every app white in seconds; lifting it brings everything back.
6. **No screenshots, no forwarding.** Reports stay inside हिंदू.

## 12. Reading reports (OA2)
- **Catalog:** `GET /catalog` → the company, the person (`name`, `p5`), the live reports this person may open on the website (id, name, section, filters, dates, levels) and `options`: the website's own full company lists for every filter kind (`projects`, `towers` with `project_id` for narrowing, `flat_types`, `floor_bands`, `facing`, `customer_type`, `sales`, `statuses`, `modes`, `banks`, `clearing`, `received_by`). Refresh it on every open; a report not in it is not shown.
- **A report:** `GET /reports/{id}?projects=a&projects=b&as_of=2026-12-01&level=tower`.
  - Filters are repeatable query values from `options`; dates are the report's own (`as_of`, or `from_date` + `to_date` for FIN-2). A value the company does not have, a filter the report does not take, a bad date, level or cursor → `422 BAD_FILTER`.
  - `level` (default `company`) picks which of the engine's lists the answer pages through; REPORTS.md lists them per report. Every page also carries the report's head (totals, checks, insights and its other short parts).
  - **Pages:** at most `size` rows (1–100, default 100) and about 60 KB before gzip. Follow `page.next` (a cursor) until it is null; `page.total` counts the level's rows. Joining the pages gives exactly the website's list.
  - `matches_website` is the engine's own tie-out (✓ / ✗ per check). `cache.age_s` says how old the answer is (≤ 180 s; a business write on the website gives a fresh one at once).
  - A report the person may not open → `403 NOT_ALLOWED`; not live or unknown → `404 REPORT_NOT_FOUND`.
- **Fair use:** more than 120 catalog / report calls a minute from one phone → `429 SLOW_DOWN`; wait `Retry-After` seconds.
- **Health:** `GET /health` needs no key and answers `ok`, `server_time` and `min_app_version` only. If the app is older than `min_app_version`, ask for an update.
- **Unlock:** `POST /unlock {pin}` checks the person's own website PIN with the website's lock (5 wrong tries in 15 minutes → 15 minutes locked). It answers `{ok: true}` or `{ok: false}` and nothing else, also while locked.
- **History:** every report read is one Global History row "Owner app report viewed · FIN-1" with the person, the device's last 4 and the filters; the same report with the same filters again within 3 minutes folds into that row. Unlock tries are in history too.
- **Website:** Settings → Owner app → **Report health** (Owner and Super Admin) runs every live report as the Owner and shows ✓ / ✗, the time in ms and any error.
