# AP-BK (MASTER_PLAN P22 + P23 + P24): the booking wizard

Preview 200 · disk ≥ 2 GB. Commits (mobile only, secret scan each): `61de47e` wizard · `14e6606` · `a79244f` Q-1610 ·
`af96a89` bookings + proof · `0481249` discount reason · `be77c9f` Q-1614 · (this report). No server change, no new
package, lock / PIN / cover logic, identity, icons and splash untouched.

## Built
- Flat card (Available + priced flats) → **"Book this flat"** → `app/book/[fid].tsx`: **Who → Price & Plan → Confirm**,
  bar hidden. The draft is memory only; the wizard remounts empty on lock / unlink / cover, after > 5 min in the
  background, and is gone when you leave it.
- **Who** (`src/book/Who.tsx`): search (400 ms), the duplicate check while typing the phone ("Already a customer: … Use
  this one"), new customer (name, phone, email) via the write client, co-applicants (name, relation, phone — stored
  on the customer, as the website does).
- **Price & Plan** (`src/book/Price.tsx`): the price route is the live breakdown (≥ 400 ms debounce, one request in
  flight, stale answers dropped); agreed flat value (discount = list − agreed) with a required reason below list;
  P5 field and rows only when the server returns P5; plan + schedule; parking slots (Available only, sent in the
  booking like the website); sales person; broker; date (the existing wheel, ≤ today, 2 years back); remarks.
  Money: paise integers in the app (`src/book/money.ts`), rupees built from the digits only at the server boundary.
- **Confirm**: summary → **Confirm with PIN** (fresh stamp) → **one Idempotency-Key** per confirm (write client);
  extra taps do nothing; "Checking…" + same-key retry after a lost answer; **Booked ✓ number** + **Open allotment
  PDF** (document route → file); just-taken / FLAT_HELD_BY_OTHER → plain text + "Back to the building"; a lock →
  the curtain, draft wiped.

## Journeys and checks
| JRN / Q | Result | File |
|---|---|---|
| JRN-1050 | search picks "Priya Thakur"; typing an existing phone shows the duplicate card | `walk_*.json`, `*_who_duplicate.jpeg` |
| JRN-1051 | customers ZZ App Test 1/2 created with a co-applicant. **KYC: not done** — see blockers | `booking_*.json` |
| JRN-1052 | agreed below list + reason, plan, broker, sales person, date, remarks (booking 2). Parking chips shown; not attached in the test bookings | `booking_C-1403.json` |
| JRN-1053 / **Q-1612** | **not run**: no PIN-linked Sales person without P5 exists in preview; the P5 field/rows are only drawn when the server returns P5 (code) | — |
| JRN-1054 / Q-1611 | PIN → confirm, 3 extra fast taps → **one request, one key, one booking** (BK-2627-3375) | `booking_C-1402.json` |
| JRN-1055 | body re-pointed at the Booked C-1601 (website refusal) → "This flat was just taken." + Back to the building; one request; nothing written | `refusal_lock_checks.json`, `glass_390_just_taken.jpeg` |
| JRN-1056 / Q-1611 | server made the booking (201), the phone lost the answer → "Checking…" → same key → replay → **one booking** (BK-2627-3376) | `booking_C-1403.json` |
| JRN-1057 | a 409 LOCKED answer mid-wizard → curtain; after the PIN the wizard is back at step 1, customer gone | `refusal_lock_checks.json` |
| JRN-1058 / Q-1614 look | Who / Price / Confirm in Glass 390, Night 390, Pearl 1024; contrast 0 fails except the shared Header title on Pearl tablet 6.95 : 7 (A-UI5 Header, unchanged) | `*.jpeg`, `walk_*.json` |
| **Q-1610** | 30 input sets (discount × P5 × 2 plans): app breakdown vs the server's price route for the same body — **0 differences** in 29 compared (1 set sent no new request); P5 ".50" refused by the server and shown as refused by the app | `q1610_*.json` |
| **Q-1613** | website `/api/bookings/{id}` = the record for both (number, flat, customer, date, value, plan, broker, status); 10 demands each; ledger reads; history `booking.create` via owner_app | `q1613_website_view.json` |
| **Q-1614** frames (web) | open wizard 1.7 %, Who → Price 0–2.4 % (was 25–29 %), typing with live preview 0–0.8 % (was 7–9 %), Price → Confirm 0 % | `q1614_frames.json` |

Test data: **2 bookings, 2 customers** — `test_data.md`. Bookings created today in the DB: exactly those 2. Not cancelled.

## Blockers / gaps
1. **KYC upload (JRN-1051)**: no camera/gallery module in package.json (`expo-image-picker` / `expo-camera` absent),
   so the BKA3a upload routes are not wired; the form says the upload comes with the next build. Needs your approval
   for `expo-image-picker` (new native module → new APK).
2. **Q-1612 / JRN-1053**: needs a Sales-person login (no P5) with a phone PIN in preview.
3. Parking attach/detach routes need `masters.flat.edit` (a master edit), so the wizard only sends chosen slots in the
   booking body (the website's way); no slot was attached in the test bookings.
4. Frame numbers are the web preview; native unverified.
