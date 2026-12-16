# AP-BK test data written to KKT preview (for the server builder to cancel through the website)

| # | Booking | Flat | Customer (new) | Phone | Co-applicant (on the customer) | Notes |
|---|---|---|---|---|---|---|
| 1 | **BK-2627-3375** | Shree Ganesh Heights · Tower C · **C-1402** | **ZZ App Test 1** | +91 9000000001 | ZZ Co One (Spouse) | list price, first plan; 4 taps → one request |
| 2 | **BK-2627-3376** | Shree Ganesh Heights · Tower C · **C-1403** | **ZZ App Test 2** | +91 9000000002 | ZZ Co Two (Spouse) | discount ₹1,00,000 "App test discount", broker "ZZ Test Broker", remarks "App test booking — to be cancelled"; first answer dropped after the server made it → same key → one booking |

- 2 bookings, 2 new customers (the limits). Both flats were Available and cost-ready; now Booked.
- Each booking created its schedule demands (10 each) and an allotment PDF was generated on "Open allotment PDF".
- KYC images: **none uploaded** — the app has no camera/gallery module (see report), so no dummy KYC exists.
- Every other check wrote nothing: just-taken (body re-pointed at the Booked C-1601 → refused), lock (a 409 LOCKED
  answer injected in the browser), PIN/price refusals (422). Bookings created today in the DB: exactly these 2.
- Not cancelled by me, as instructed.

## AP-BK-r1
- No new customers or bookings.
- KYC: two upload sessions for co-applicant "ZZ Co Two" (customer ZZ App Test 2), both using a generated dummy PNG.
  - The first was cut on purpose and left unfinished; the server lets it expire.
  - The second completed ("Uploaded ✓").
- The wizard walks (360 px set, reduce motion, header contrast) never pressed Confirm.
