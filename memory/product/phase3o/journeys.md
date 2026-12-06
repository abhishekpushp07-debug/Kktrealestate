# Phase 3O: Journeys (acceptance criteria)

Logins are in `/app/memory/test_credentials.md`. Name test records `tscheck-3o-*` and purge them afterwards. Don't touch the owner's data (Veena Vatika, ORION plans, PUSHKAR, GOPAL 7941) or the SGH demo bookings, apart from what REQ-656 changes on their next stage raise.

Example booking: ₹1 Cr, P5 ₹60 L, Account ₹40 L, GST 1 %, P5-first, not agreed. Stage plan: Booking 10 %, then stages taking the cumulative to 50 %, 64 %, 70 %, 80 % and 100 %.

- **JRN-359 Overflow to Account once P5 is fully billed**
  - superseded: [JRN-304 (held until agreement: at 70 % ₹6 L held, at 90 % ₹26 L held, "Nothing held is billed")]
  - steps: Book the example, then mark stages complete up to cumulative 64 %, 70 % and 80 %.
  - expected:
    - At 64 %: P5 ₹60,00,000 and Account ₹4,00,000, with no remark.
    - At 70 %: a new Account bill of ₹6,00,000 + GST ₹6,000, carrying the remark "Agreement pending — complete it immediately". Totals are P5 ₹60 L and Account ₹10 L.
    - At 80 %: a new Account bill of ₹10,00,000 + GST ₹10,000, with the remark. Totals are P5 ₹60 L and Account ₹20 L.
    - "Held until agreement" appears nowhere.
- **JRN-360 Remark and alert everywhere**
  - steps: After JRN-359, open the booking page, Payment dues, Customer 360, the Agreement desk and Home. Download the demand letter for the 70 % bill. Check the portal schedule (via the API if the portal is off).
  - expected:
    - The remark is visible on the bill row on each of those screens and on the demand letter PDF (with ₹).
    - The Agreement desk and Home show "Account billing beyond 10 % — agreement pending" with a count of 1.
- **JRN-361 Agreement afterwards**
  - superseded: [JRN-309 (only its clause "the Account catch-up bill for the held amount … at 70 %: ₹6,00,000 + ₹6,000")]
  - steps: Record full P5 receipts, then do Agreement done.
  - expected:
    - The agreement saves. No catch-up bill is raised, because nothing is outstanding.
    - Later stages bill P5-first and then Account, as before.
- **JRN-362 Nothing else changed**
  - steps: Compare proportional bookings, existing bills, receipts and ledgers, and the Universal books before and after.
  - expected:
    - Existing records are identical (Q-96 checksum).
    - Proportional bookings' schedules are identical.
    - Tie-out 0 and oldmodel 8/8.
    - Account billed + P5 billed = s × D for every P5-first booking.
