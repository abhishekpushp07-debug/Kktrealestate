# AP-DOC test data (KKT preview, 16 Dec 2026)

The only writes were customer share links. Each one runs out by itself after 900 s.

| # | Booking | Customer | Document | Run | Ran out |
|---|---|---|---|---|---|
| 1 | BK-2627-3377 (cca79a37…) | ZZ App Test 3 | Allotment letter (register 1350a80b…) | Q-1651 run 1: double tap | about 05:13 |
| 2 | same | same | same | run 1: answer dropped once | about 05:13 |
| 3 | same | same | same | run 1: dropped before sending once | about 05:13 |
| 4 | same | same | same | run 1: answer dropped twice (the plain tap after it reused this key, so it made no link) | about 05:13 |
| 5 | same | same | same | run 2: answer dropped twice; the next two taps re-sent this live link | about 05:15 |

- Total: **5 share links**, which is the limit. All are on one ZZ App Test 3 booking.
- Nothing else was written. I made no payments, documents, customers or bookings.
- These were answered by the test browser, so nothing reached the server:
  - the 404 for an expired file link (JRN-1082);
  - the 413 TOO_LARGE answer;
  - the 403 for a missing share right (JRN-1083);
  - the sample links in the theme screenshots (`TEST-ONLY`).
- Reading checks were GETs only and fetched each PDF once:
  - Q-1650: 50 files;
  - register parity: 10 bookings;
  - JRN-1084: the store build.
- The phone links used for testing were revoked at the end of each run.
