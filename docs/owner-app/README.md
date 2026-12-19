# हिंदू: the owner app (guide for the App Agent)

**हिंदू** (Hindu) is the Android owner app for KKT's ERP. It is a **read-only window** on the website's reports for the Owner and the partners, and it never adds, edits or deletes anything.

- **Every report** with its 10 points is in [`REPORTS.md`](REPORTS.md).
- **The machine-readable contract**, with one sample answer per report, is [`contract.json`](contract.json).
- **What is live (OA2 + OA3a + EL1):** `POST /link` (ask), `GET /link` (poll), `POST /unlink`, `POST /panic` (§5), `GET /lock-state` (§6), `GET /me`, `GET /catalog`, `GET /reports/{id}` for **FIN-1, FIN-2, FIN-3, INV-1, PRJ-1, CUS-1, SAL-1, UNI-BOOK, CASH-DAY and HISTORY**, `GET /health` and `POST /unlock` (see §12). Every other report answers `404 REPORT_NOT_FOUND` until its pocket (OA3a: CUS-1; OA3b: the rest) and is not in the catalog. Build those against the contract and its samples.

## 1. Name and look
- **Name:** हिंदू (launcher label "हिंदू"). Package suggestion: `in.kkt.hindu`.
- **Look:**
  - The opening screen is calm and devotional.
  - Inside, the app is clean and businesslike: white or deep-navy cards, ₹ with Indian grouping (₹1,27,91,781), large readable figures.
- **Words:** English labels inside (the website's words). The cover carries only the day's deity name in Devanagari (§2).

## 2. Opening screen — the cover (every time the app opens)
> Owner's decisions: Dec 2026 (5 pictures) and AP-UL, app 1.0.2 (7 pictures + the water hold). Constants: `mobile/src/config.ts`; behaviour and proof: `mobile/qa/apul/README.md`.
- **Pictures:** exactly **7 devotional pictures**, in order: Mahadev, Shri Vishnu, Shri Krishna, Shri Ram, Maa Durga, **Shri Ram Darbar**, **Shri Hanuman**. Full-bleed, aesthetic.
  - **One per day**, rotating by the phone's date (day number **mod 7**, the same on every phone that day). The user may swipe to change it (a released swipe > 40 dp); small deity dots sit above the box; no auto-advance.
  - **Use royalty-free or generated images only; never copyrighted photos.** Bundle them in the app at about 1080 × 1920, WebP, ≤ 250 KB each.
- **Title:** only that deity's name in English, centred near the top. **Nothing else is written:** no logo, no company name, no "PIN" label, no "Link this phone" (removed in AP-UL).
- **The glass box:** one faint liquid-glass box near the bottom (full width minus 16 dp, 20 dp above the bottom inset, radius 28), about **1.5 inch** tall (`BOX_INCHES` 1.5 → 240 dp, clamped 200–260 dp; dp is 1/160 in, so it is close to, not exactly, 1.5 in on every phone). No text or icon in it; screen readers skip it.
  - **Look (AP-UI6):** the box is styled as a clear glass water bar with a glowing waterline; the behaviour below is unchanged.
- **The water hold (unlocking):**
  - Press and **hold anywhere for 3 s** (`HOLD_MS` 3000): only a faint shimmer runs along the rim while holding.
  - Then the water flows in and fills the box in **≈ 1.5 s** (`FILL_MS` 1500); a light haptic tick when full.
  - **Lifting early drains** the water (`DRAIN_MS` 600 from full; a part-filled box drains in its share). A sideways move > 12 dp (`HOLD_CANCEL_DP`) cancels the hold.
  - No PIN digits count before the box is full: the hidden input does not exist until then.
  - **Reduce motion:** the same timings, a plain fill (no stream, droplets, bubbles or shimmer).
- **Hidden PIN (once the box is full, a linked phone):** there is **no visible box for digits and no keypad**.
  - The hidden input mounts and gets focus, so the phone keyboard comes up. Typed digits show nothing: no dots, no vibration.
  - **Sending:** the digits go to the server (`POST /unlock`, §6) when typing stops for 1.5 s after 6 digits, or at once at the 10th digit (the unlock code is 10 digits). Fewer than 6 digits are dropped after 5 s.
  - **Right PIN:** Home opens at once.
  - **Wrong PIN:** the keyboard closes and the water drains; nothing else changes. **20 s untouched** (`PIN_OPEN_IDLE_MS` 20000) does the same.
  - **After 5 wrong tries:** the server's own PIN lock (15 minutes) answers every try as wrong. The screen looks exactly the same. A right PIN resets the count.
  - The company code is **never** asked here.
- **Not linked yet:** the same cover; after the hold and the fill, the **link form** opens (company code + email + PIN, §4) and the box empties behind it.
- **Every re-open** (lock, background, a fresh start) is a new cover with an empty box: **hold + PIN only**. Company code and email are asked only on the link form.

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
  - **Drill (OA-DR):** a figure with a `drill` token (head figures: `data.drill` {figure path: token}; rows: their own `drill` key) can be tapped. The app then calls `GET /api/owner-app/v1/reports/{id}/drill?d=<token>` and shows `{rows, columns, total, next_cursor}`. These are the rows the website's drill shows for the same person, figure and filters, in the same order. Follow `next_cursor` with `&cursor=`; each page is ≤ 100 rows and ≤ 100 KB. Reports: FIN-1, FIN-2, FIN-3, INV-1, PRJ-1, CUS-1, SAL-1 (UNI-BOOK, CASH-DAY and HISTORY are row lists already). A token works only on this phone, for its report, the same day, for 180 s. Otherwise the answer is `422 BAD_DRILL` and the app opens the report again (no rows). The drill sheet is read-only and follows the same P5 rule as the report.
- **Books (OA-BK, server ready; the app screens come in AP-DL):** `GET /api/owner-app/v1/books/kinds` lists the PDF / XLSX books this person may make on the website: the Universal book (only with the Universal right and P5 rights), every Powerful report they may open, and Global history (only with its export right). CASH-DAY has no file on the website, so it is never offered. `POST /books {kind, format, filters}` → `202 {book_id}`; poll `GET /books/{id}` (`building` → `ready` | `failed`), then `GET /books/{id}/file`. The file is the website's own book for the same person and filters. One book at a time per phone (a second → `429 SLOW_DOWN`, Retry-After). A file works only for the phone that asked for it, for 24 hours; otherwise `404`. **Since 12.0.1 (OABK-I1):** `POST /books` needs an `Idempotency-Key` (`428 IDEMPOTENCY_KEY_REQUIRED` without one); a resend with the same key returns the first answer (the same `book_id`, `Idempotent-Replay: true`) and starts nothing. `GET /books` lists this phone's books from the last 24 h, recent first, each as `GET /books/{id}`. The books and documents file routes send `Access-Control-Expose-Headers: Content-Disposition`, so a browser build can read the file name.
- **Filters (REQ-1073):** every filter is a **multi-select over the full company-wide list**. A report screen offers only the filters its catalog entry lists (`reports[].filters`), with the lists from `GET /catalog` → `options`. The kinds that exist: projects, towers, flat types, floor bands, facing, customer type, sales person, booking status, payment mode, bank, cleared / in hand / bounced, received by, payment plan, payment method, staff member, module, kind of change (REPORTS.md has each report's own list).
  - Picking projects narrows towers; picking towers narrows flats and customers.
  - Each filter has search, "Select all" and "Clear".
  - Dates: "as of" for position reports; "from – to" for period reports (FIN-2, FIN-4, Inquiries, day book, history).
  - Remembering the last filters per report on the phone is a later item (not in this version).
- **Settings:** company name and code (read-only), linked phone name, "Change PIN" (asks the old PIN), app version, "Unlink this phone".
- **Pull to refresh** everywhere. The server caches answers ≤ 3 minutes.

## 4. Linking a phone (first time only)
1. On the cover hold until the box is full (§2): an unlinked phone opens the link form.
2. Enter **company code + email + PIN** (LE1, 12.2.4): the person's website email (any case) and their own website staff PIN (an Owner, or a partner with their own PIN).
   - The older body **company code + phone number + PIN** still works (the installed APK v2). Send email **or** phone: both or neither → `422`.
3. `POST /link` (with a `device_id` and a `device_name`) answers `pending` and a one-time `poll_secret`. The app shows "Waiting for the Owner to approve this phone on the website".
   - A wrong code, email or phone, or PIN, a person with no PIN set, or a person whose role lacks Owner app access, all get the same refusal (`401 INVALID_CREDENTIALS`; by email "Company code, email or PIN is wrong").
   - 5 wrong PINs lock that person's PIN for 15 minutes (`423 PIN_LOCKED`, the website's own PIN lock); email and phone tries count together.
   - The Owner's Pending list on the website shows the person, the email (or masked phone) they used and the device name.
   - More than 10 link requests a minute from one network → `429 SLOW_DOWN`; wait `Retry-After` seconds.
   - A request expires after 24 hours. A person has at most 3 waiting requests and 3 linked phones.
4. The Owner approves the phone on the website (Settings → Owner app → Pending → Approve).
   - The app polls `GET /link` with `Authorization: Bearer <poll_secret>` every 15 s while open. Pending → `401 LINK_PENDING`; rejected or expired → `401 LINK_REVOKED`.
   - The first poll after approval returns the **device key**, once. Keep it in the Android Keystore; it is never shown again. Send it as `Authorization: Bearer <device key>` on every call.
   - `GET /me` then answers the person's name, role and company, and (AT2, 12.1.1) `rights`: their website permission strings, sorted, read fresh, and (AT3, 12.1.2) `user_id`: their own id (grey out Approve on their own waiver request, as the website does). Show an action button only when the website would (`can(right)`); the server still decides.
5. From then on, every entry typed on the cover goes to `POST /unlock` (§6). The server checks the person's own website PIN. The app keeps no PIN and no PIN hash.
- **Partners:** each partner links their own phone with their own login and PIN, and the Owner approves each one.
  - A partner sees exactly what their website rights allow. Without P5 rights there are no P5 figures at all.
- **One phone, one person:** linking a second person on the same phone replaces the first (after a confirm).

## 5. Unlink — and panic
- **"Unlink this phone" (Settings) depends on who is linked** (`GET /me` → role):
  - **Owner or Super Admin:** it is the **company panic**. One confirm: "पूरी कंपनी लॉक करें?" → `POST /panic` → answer `200 {"wipe": true}` → wipe everything → the empty cover (the hold then opens the link form). The server locks the whole company (like the 6-digit lock code) and ends this phone's link.
  - **Every other role:** the normal unlink. Confirm → `POST /unlink` → wipe everything → the empty cover. Nothing is locked.
  - "Wipe everything" = the device key, cached answers and remembered filters.
- `POST /panic` from a non-Owner / non-Super-Admin link → `403 OWNER_OR_SUPER_ADMIN_ONLY` (the app never sends it for them).
- **From the website:** the Owner can revoke a phone. On its next call the app gets `401 LINK_REVOKED` and wipes everything the same way, without saying why.
- **The key also ends at once** when the person's website account is deactivated, their role loses Owner app access, or the company is suspended. A website PIN change does not end it.

## 6. Emergency lock (EL) — the real server (EL1)
- **The two codes** are set by the Owner on the website (Settings → Emergency Lock): a **6-digit lock code** and a **10-digit unlock code**. They can be typed into the cover's hidden PIN like any PIN; the app never knows which is which.
- **`POST /unlock {"pin": "<6 or 10 digits>"}`** (key in `Authorization: Bearer <device key>`). The answers:
  - `200 {"ok": true}` → the right app PIN: open Home.
  - `200 {"ok": false}` → wrong (also a wrong lock/unlock code, a PIN lockout, or a company throttle): clear silently, stay on the cover.
  - `409 {"code": "LOCKED"}` → **locked now** (this entry was the lock code, or the company is already locked): wipe cached answers and filters, **keep the device key**, show the cover.
  - `200 {"ok": false, "unlocked": true}` → the 10-digit unlock code lifted the lock: stay on the cover; the next right PIN opens Home.
- **`GET /lock-state`** → `200 {"locked": true|false}`. It works while locked (like `/unlock`). Call it on open, on every return to the foreground, and every 15 s while inside.
- **While locked**, every other route (catalog, reports, me, link, unlink, panic) answers `409 {"code": "LOCKED"}`. On any 409 LOCKED: wipe the cached answers and filters at once, keep the key, show the cover. Nothing is shown until `/lock-state` says `false` and a right PIN is typed.
- The website side: the lock turns every open website screen white (≤ 7 s) and ends all website sessions. Unlocking brings everything back; nothing is deleted.

## 7. Offline
- Every report answer opened is cached (encrypted) with its "as of".
- Offline, the app shows only cached answers under a grey band: "Offline · as of 03 Dec 2026, 6:42 pm".
- A report never opened shows "Not available offline". Nothing is computed on the phone.

## 8. Privacy
- **Screenshots and recording:** `FLAG_SECURE` on every window after the PIN, and the preview in recent apps is hidden.
- **Notifications** carry no data: at most "हिंदू: new update available".
- **No analytics or crash SDK** may send report data off the phone.
- **Storage:** the device key is kept in the Android Keystore (Expo: `expo-secure-store`); cached answers are encrypted with a Keystore key and wiped on unlink, on panic and on 409 LOCKED (the key itself only on unlink / panic / LINK_REVOKED).

## 9. The rules (REQ-1075)
- **Read-only:** only GET report routes, plus link / unlock / unlink / panic. No entry, edit or delete anywhere.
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
| 409 `LOCKED` | wipe cached answers + filters (keep the key) → the cover (§6) |
| 422 `BAD_FILTER` | "Some filters no longer exist — reset?" |
| 429 `SLOW_DOWN` | waits `Retry-After` seconds and retries silently |
| 5xx or offline | the cached answer with the offline band |

## 11. The owner's golden rules
1. **The app only shows; it never changes anything.** Every entry is made on the website.
2. **A figure in the app is the website's figure.** If ✗ ever shows, tell the office; do not use the number.
3. **Your PIN is yours.** Never share it. A partner links their own phone with their own PIN.
4. **Lost phone? Unlink it from the website at once.** Its data is wiped the next time it connects.
5. **In doubt, lock.** The emergency lock (or "Unlink this phone" on an Owner phone) puts every app back to its cover in seconds; lifting it brings everything back.
6. **No screenshots, no forwarding.** Reports stay inside हिंदू.

## 12. Reading reports (OA2)
- **Catalog:** `GET /catalog` → the company, the person (`name`, `p5`), the live reports this person may open on the website (id, name, section, filters, dates, levels) and `options`: the website's own full company lists for every filter kind (`projects`, `towers` with `project_id` for narrowing, `flat_types`, `floor_bands`, `facing`, `customer_type`, `sales`, `statuses`, `modes`, `banks`, `clearing`, `received_by`). Refresh it on every open; a report not in it is not shown.
  - **Headline (OA-HL):** each report also has `headline` {key, value, unit}: its one home-card figure (FIN-1 balance due, FIN-2 collected, FIN-3 overdue, CUS-1 due, INV-1 available, PRJ-1 sold %, SAL-1 bookings this month, UNI-BOOK received, CASH-DAY P5 in hand). It comes only from this person's already-warm answer of that report. It is `null` while cold: show the card without a number. HISTORY has none. The catalog never builds a report and writes no History.
- **A report:** `GET /reports/{id}?projects=a&projects=b&as_of=2026-12-01&level=tower`.
  - Filters are repeatable query values from `options`; dates are the report's own (`as_of`, or `from_date` + `to_date` for FIN-2). A value the company does not have, a filter the report does not take, a bad date, level or cursor → `422 BAD_FILTER`.
  - `level` (default `company`) picks which of the engine's lists the answer pages through; REPORTS.md lists them per report. Every page also carries the report's head (totals, checks, insights and its other short parts).
  - **Pages:** at most `size` rows (1–100, default 100) and about 60 KB before gzip. Follow `page.next` (a cursor) until it is null; `page.total` counts the level's rows. Joining the pages gives exactly the website's list.
  - HISTORY: `page.total` is the rows of this website page (the website pages HISTORY itself; `page.next` goes on to its next page).
  - **As of:** every answer has `as_of` (the business day) and `generated_at`. CASH-DAY and HISTORY answer `as_of: null` (they cover a period): show CASH-DAY's `data.date_to`, and HISTORY's `generated_at`.
  - **Units:** every figure key's unit is in `contract.json` → `reports[].units` (money in paise, CASH-DAY's plain keys in rupees, counts, percents, days, sq ft, durations, text).
  - `matches_website` is the engine's own tie-out (✓ / ✗ per check). `cache.age_s` says how old the answer is (≤ 180 s; a business write on the website gives a fresh one at once).
  - A report the person may not open → `403 NOT_ALLOWED`; not live or unknown → `404 REPORT_NOT_FOUND`.
- **Fair use:** more than 120 catalog / report calls a minute from one phone → `429 SLOW_DOWN`; wait `Retry-After` seconds.
- **Health:** `GET /health` needs no key and answers `ok`, `server_time` and `min_app_version` only. If the app is older than `min_app_version`, ask for an update.
- **Unlock:** `POST /unlock {pin}` checks the person's own website PIN with the website's lock (5 wrong tries in 15 minutes → 15 minutes locked). Its four answers (ok, wrong, 409 LOCKED, unlocked) are in §6.
- **History:** every report read is one Global History row "Owner app report viewed · FIN-1" with the person, the device's last 4 and the filters; the same report with the same filters again within 3 minutes folds into that row. Unlock tries are in history too.
- **Website:** Settings → Owner app → **Report health** (Owner and Super Admin) runs every live report as the Owner and shows ✓ / ✗, the time in ms and any error.

## 13. Inventory (BKA1a, server ready; ships with R12)
- `GET /sales/projects` → the website's projects list for this person, each with `inventory_summary` (the website's counters). `GET /sales/projects/{id}/towers` → its towers. `GET /sales/towers/{id}/grid` → the website's tower grid; floors come in pages of about 60 KB: ask again with `floor_cursor` = `next_floor_cursor` until it is null. `GET /sales/flats/{id}/card` → the website's flat card.
- Every answer is exactly what the website shows this person: the status is the display status unless the person has the real-status right, and hold/booking detail appears only for them. A project, tower or flat outside the person's projects → `404`. No inventory right → `403 PERMISSION_DENIED`. Locked company → `409 LOCKED`. Fair use: the 120-a-minute report limit (`429 SLOW_DOWN`).
- Read-only: nothing here writes or adds a history row.

## 14. Present mode (BKA1b, server ready; ships with R12)
- `GET /sales/flats/{id}/present` → only the customer-safe fields (flat, floor, tower, type, area, facing, corner, the display status, list price, the project's signed photos, CMS hero/video/tour/brochure/map, the floor plan of the flat's floor). Never P5/cash, hold detail, booking ids or the real status, even for the Owner.
- `POST /sales/flats/{id}/present/cost-sheet {payment_plan_id?}` → the website's cost breakdown at the list price (Account only, no discount) with the chosen applicable plan's schedule (default: the first). Only for people who may book on the website (`sales.booking.create`); hide the button otherwise. `409 COST_NOT_SET` / `409 PLAN_NOT_APPLICABLE` pass through.
- Booking wizard helpers: `POST /sales/flats/{id}/price` (the website's price card as it is; booking staff see the P5 / Account split, §18), `POST /sales/bookings/breakdown-preview`, `GET /sales/flats/{id}/plans`.
- Leaving Present mode asks the PIN (D4).

## 15. Customers (BKA3a, server ready; ships with R12)
- Reads (the website's own answers for this person): `GET /sales/customers?q=&page=&page_size=` (the website search, newest first, 20 a page), `GET /sales/customers/check-duplicate?phone=&pan=&exclude_id=`, `GET /sales/customers/{id}` (masked; PAN/Aadhaar are never revealed on the phone).
- Writes (the writer lane below): `POST /sales/customers` (the website's customer form body, co-applicants and KYC numbers included; the next gap-free number), `PATCH /sales/customers/{id}` (send `version`; a stale one → `409 VERSION_CONFLICT`).
- KYC files for a co-applicant, the same two ways the website uploads:
  1. `POST /sales/customers/{id}/kyc/upload-url {co_applicant_id, kind: kyc_pan|kyc_aadhaar|kyc_other, filename, size, sha256}` → `mode: signed` (PUT the bytes to `signed_url`), `tus` (over 6 MB, resumable), `done` (the same file is already stored), then `POST …/kyc/uploads/{upload_id}/confirm`; or `mode: server` →
  2. `POST …/kyc/uploads {co_applicant_id, kind, filename, size}` → `PUT …/kyc/uploads/{id}/parts/{n}` (raw bytes, `X-Part-Sha256`, 5 MB parts) → `POST …/kyc/uploads/{id}/complete`.
  - The website's rules: `sales.customer.edit`, 10 MB, PDF/JPG/PNG/HEIC. The co-applicant must be this customer's.

## 16. The writer lane (every app write; BKA3a first)
- Each write: a linked phone, the person's rights read fresh (never the 30 s read cache), the website route's own right, Emergency Lock → `409 LOCKED` with nothing written, 30 writes a minute per phone → `429 SLOW_DOWN` + `Retry-After`, and a per-server write queue (busy → `429 SLOW_DOWN`).
- **`Idempotency-Key` header, required:** one new id per user action (8–128 of `A-Z a-z 0-9 _ -`). Retries of the same action send the same key and the same body.
  - no key → `428 IDEMPOTENCY_KEY_REQUIRED` (as the website's payments), nothing written;
  - the same key with another body (or route) → `422 IDEMPOTENCY_MISMATCH`, nothing written. A changed body needs a new key;
  - the same key while the first send is still being made → it waits up to 5 s for that answer, else `409 IDEMPOTENCY_IN_PROGRESS` (send it again);
  - a stored answer comes back as it was (header `Idempotent-Replay: true`) for 24 h, and nothing is written again.
- What is stored (status → stored?):

| Answer | Stored? |
|---|---|
| 2xx | yes |
| 400, 410, 413, 415, 422 (validation and business rules) | yes |
| 409 DUPLICATE_PHONE, DUPLICATE_PAN, VERSION_CONFLICT | yes |
| any other 409 (LOCKED, IDEMPOTENCY_IN_PROGRESS, UPLOAD_INCOMPLETE, "just taken" …) | no |
| 401, 403, 404, 423, 428, 429 | no |
| 5xx | no |

  - "No" means the key is free again, so the same key can be sent once the lock, rate limit, rights or outage has passed.
  - A phone that loses the connection sends the same key again: a finished write answers from the store. If a server stops in the middle of a write, that key answers `409 IDEMPOTENCY_IN_PROGRESS` until it ends (24 h), so it is never written twice.
- History: the website's own audit rows, tagged `via: owner_app`.

## 17. Holds (BKA3b, server ready; ships with R12)
- Reads: `GET /sales/hold-reasons` (the website's master list), `GET /sales/flats/{id}/hold` (status, version and the hold detail as the website's flat card shows it to this person; no detail without the real-status right). Present never shows hold detail.
- Writes (the writer lane, §16): `POST /sales/flats/{id}/hold {reason_id | note, for_customer_id, for_user_id, hold_days | expires_at, version}`, `POST …/release {note, version}`, `POST …/undo {token}` (the `undo_token` of this person's hold / release answer, inside the website's window).
- The website's own rule set decides (A3 `POST /api/inventory/status`): `inventory.hold.create` / `inventory.hold.release`, another person's hold only with `inventory.hold.release_any`, a reason from the master or Other + a note, an expiry is required. Two holds at the same moment: exactly one wins.
- Answers:
  - changed → the website's answer unchanged (`changed`, `undo_token` …);
  - the flat skipped → `409` with the website's own skip code and reason (`NO_CHANGE` already on hold, `NOT_YOUR_HOLD`, `LOCKED` booked/sold, `NOT_MANUAL`, `VERSION` changed by someone), or `403 PERMISSION_DENIED`, plus `skipped`. None is kept by the key, so a retry is real;
  - already held **by you for the same customer** → `200` with the current hold (a retry after a lost answer looks like success), not kept.
- Expiry stays with the website's sweep.

## 18. Booking create (BKA3c, server ready; ships with R12)
- `POST /sales/bookings` sends the website's booking body (BookingIn: flat, customer, plan, discount + reason, cash_in_agreement / P5 split, co-applicants, parking, broker, lead, sales person, booking date). It runs the website's own create, so the booking, flat, ledger, demands, documents, lead conversion, letters and History are exactly the website's (tagged `via: owner_app`). The writer lane applies (§16).
- **PIN first:** a successful `POST /unlock` within the last 120 s allows **one** create. Without it → `401 PIN_REQUIRED`, nothing written; ask for the PIN and send again (the same Idempotency-Key is fine).
  - **A new PIN is needed after any failed attempt that reached the server** (e.g. `409` "was just taken", `409 LOCKED`): the stamp is used once the request has passed the rights and body checks. A refused right (`403`) or a bad body (`422`) keeps it.
  - A replay of the same key (lost answer) needs no PIN: it returns the stored booking.
- Price (WP5 rule): `POST /sales/flats/{id}/price` is the website's price answer as it is. People with the booking right see and enter the P5 / Account split. Present and the Present cost sheet never show P5.
- Wizard reads: `GET /sales/settings/bookings`, `GET /sales/parking?project_id=`, `GET /sales/sales-users`. Parking: `POST /sales/parking/{slot_id}/attach {flat_id}` and `POST …/detach` (masters.flat.edit, the writer lane).

## 19. Bookings read (BKA3d, server ready; ships with R12)
- `GET /sales/bookings` (the website's list: search, status, project / tower / customer, dates, `view=compact`, page / page_size or cursor), and per booking `GET /sales/bookings/{id}`, `/demands`, `/actions`, `/plan-timeline`, `/ledger`, `/cash-band`, `/bundle`, `/cancellation-preview`, `/refunds`.
- Each answer is the website's answer for this person: the same rights (the ledger needs `finance.ledger.view`, else the website's 403), the same project scope (another project's booking → 404), the same P5 rule (WP5: booking staff see the booking's P5 / Account split; `/cash-band` follows the website).
- **Parts:** an answer is at most 60 KB. Long lists (the list's items; the booking's demands then payments; the ledger's rows; the bundle's demands, payments, ledger rows and timeline rows; refunds) come in parts: send `next_part` back as `?part=` until it is null. Every part carries the whole answer's other keys (totals, counts, the booking head) unchanged; join the lists part after part.
- Report drills: a drill row (OA-DR) that names a booking also carries its `booking_id`; open it with `GET /sales/bookings/{id}`.
- Reader lane: 120 calls a minute per phone (429 SLOW_DOWN); locked → 409 LOCKED.

## 20. Payments (BKA5a, server ready; ships with R12)
- Reads (reader lane): `GET /sales/payments` (the website's list and filters; items in parts), `/sales/payments/summary`, `/sales/payments/demands` (open demands; parts), `/sales/payments/cheques-in-hand` (parts), `/sales/payments/{id}`; `POST /sales/payments/allocation-preview {booking_id, amount, payment_mode_id}` (no write); the masters `GET /sales/payment-modes` and `/sales/bank-accounts` (read only). Each is the website's answer for this person: its rights, its project scope (another project's payment → 404), its P5 rule (WP5).
- Writes (writer lane, `Idempotency-Key` required): `POST /sales/payments` (the website's PaymentIn: booking, amount, date, mode, share, instrument, bank account, against / other-charge line, allocation) and `POST /sales/payments/{id}/clear`, `/bounce {reason}`, `/reverse {reason}`.
- **Each write needs a fresh `/unlock` (≤ 120 s), spent by one attempt that reaches the server.** A new PIN is needed after any failed attempt that reached the server; the same key replays its stored answer without a PIN. No PIN → 401 PIN_REQUIRED.
- The website decides everything else and its errors come back as they are: the share (CASH = the P5 share, else Account; `SHARE_MISMATCH`, `P5_NOT_FOR_ACCOUNT`), GST / other charges on the Account side only, a bank account and a reference for non-cash modes, the payment date on or after the booking date, the cap (`BUCKET_EXCEEDS_AGREED`), clear-at-once modes vs pending cheques, the receipt number (gap-free), the allocation. Locked → 409 LOCKED.
- Clear / bounce / reverse also check this person's project scope (another project's payment → 404).

## 21. Booking documents (BKA5b, server ready; ships with R12)
- `POST /sales/documents/request` with `kind` = `receipt` (payment_id), `demand_letter` (booking_id + demand_id), `statement`, `cost_sheet`, `allotment` (booking_id) or `register` (doc_id): the website's PDF for this person, with the website's right, scope, P5 rule and 403 / 404. Answer: `{file, bytes, expires_in_sec: 120}`.
- `GET {file}` returns the PDF (`application/pdf`, the website's file name), only to the same phone link and company within 120 s; anything else is 404 with no detail. Ask again after 120 s.
- A document over 5 MB → 413 `TOO_LARGE` (open it on the website); a document is never cut. While the company is locked every document route answers 409.
- `GET /sales/documents/register`: the website's document register (filters, limit) for this person.
- `POST /sales/documents/{doc_id}/share` (writer lane, `Idempotency-Key`, no PIN): the website's share link, 900 s; the same key returns the same link.

## 22. Booking lifecycle (BKA-LIFE L1, server ready since 12.1.0)
- Writes (writer lane, `Idempotency-Key`, **a fresh `/unlock` each**): `POST /sales/bookings/{id}/cancel` (the website's CancelIn: reason, deduction …), `/agreement-signed`, `/agreement-signed/correct`, `/other-charges/demand`. Reads: `GET /sales/bookings/{id}/agreement` (the agreement card, with its revisions) and `/cancellation-preview` (BKA3b).
- The website's rights, project scope, refusals and order of checks: right → body → PIN → the website. An attempt that reaches the website spends the PIN, even when the website then refuses it.
- The website's own rules pass through as they are, e.g. a `p5_first` booking can't be marked signed on the old route (422), and a charge already demanded answers 409 `ALREADY_DEMANDED`.

## 23. Waivers (BKA-LIFE L2, server ready since 12.1.0)
- Reads: `GET /sales/waivers` (the website's list and filters), `GET /sales/waiver-register` (JSON). The credit note: `POST /sales/documents/request` with `kind = credit_note` + `waiver_id` (as §21). **The app only gives the credit notes of this person's projects** (another project → 404). The website does not check the project yet (until WPF2b).
- Writes (writer lane, `Idempotency-Key`): `POST /sales/waivers` (request), `/waivers/{id}/approve`, `/reject`, `/cancel`.
- **PIN (`/unlock`)**: approve and cancel always. A request needs it only when the website approves it at once (the Owner's own request). Reject needs none.

## 24. Transfer, swap, complete and refunds (BKA-LIFE L3, server ready since 12.1.0)
- Writes (writer lane, `Idempotency-Key`, **a fresh `/unlock` each**): `POST /sales/bookings/{id}/transfer` (TransferIn: new flat, reason, price handling …), `/swap` (other booking, reason), `/complete`, and `POST /sales/refunds/{id}/pay` (paid date, mode, bank account, reference).
- Reads: `GET /sales/bookings/{id}/refunds` (§19, in parts) and `GET /sales/refunds` (the website's list: status, project, page).
- The website decides everything else: pending cheques block a transfer (`PENDING_PAYMENTS`), complete needs the construction at 100 % and no dues (`HANDOVER_BLOCKED`), a refund is paid once (`REFUND_NOT_PENDING`). Locked → 409 LOCKED.


## Security: P5 visibility (WP5)
- Booking and payment screens: the P5/Account split is booking-staff data. It is shown to people with the booking or finance route rights, exactly as on the website. Sales books deals with a cash part.
- Company-wide P5 reports and books (cash vs account, the Universal book, P5 chapters): only for people with the P5 right (`reports.cash_vs_account.view`).
- Present mode: never shows P5 or cash, to anyone.
- The booking-wizard price call follows the website in the booking pockets (BKA3c): people with the booking right see and enter the split.
