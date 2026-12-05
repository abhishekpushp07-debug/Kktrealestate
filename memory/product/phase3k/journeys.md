# Phase 3K: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`. Money in whole ₹. All 3J v2 journeys stay valid.

## 3K-A Home-loan file
- **JRN-246** Open a loan file
  - steps: On an active booking add a loan file: bank (new bank added on the fly), branch, loan account no., sanction ₹30,00,000 on a date, upload the sanction letter, status Sanctioned.
  - expected: Saved with an activity-log entry; booking file shows the loan section; "Still to come from bank ₹30,00,000"; bank letters offered.
- **JRN-247** Disbursements tie out
  - steps: Post two receipts by "Loan disbursement" ₹10,00,000 and ₹5,00,000; reverse the second.
  - expected: Disbursed so far ₹10,00,000 then ₹15,00,000 then ₹10,00,000; still to come follows; receipts settle Account bills; three totals unchanged.
- **JRN-248** Bank letters
  - steps: Generate "No objection / permission to mortgage" and "Demand letter to bank".
  - expected: Both PDFs carry the loan account no. and bank; the demand letter shows current Account dues only; no P5 part, no "cash" word.
- **JRN-249** Sanction above agreement warns
  - steps: Set sanction above the Total agreement value.
  - expected: Warning "Sanction is above the agreement value"; save allowed.

## 3K-B Registration
- **JRN-250** Record registration
  - steps: On a signed booking enter registered on, document no., sub-registrar office, stamp duty ₹3,12,000, registration fee ₹30,000, paid by Customer, upload the registered copy.
  - expected: Saved and logged; three totals unchanged; Registration register lists it with the duty / fee totals.
- **JRN-251** Bad dates refused
  - steps: Enter a registered-on date before the signed date; one in the future.
  - expected: Both refused with the reason; correcting a saved date is logged as a correction.

## 3K-C Possession & handover
- **JRN-252** Offer possession
  - steps: On a booking whose tower is at 100 % mark Possession offered; try the same on a tower below 100 %.
  - expected: Offer letter generated; offered date on booking and portal; below 100 % refused with the reason.
- **JRN-253** Handover with snags
  - steps: Raise two Snag service requests; fix one; open the handover form; fill keys, meters, documents checklist, photo, acknowledgement; proceed.
  - expected: Form shows 1 open snag and asks for a reason; with money due or a pending cheque it's blocked as today; once clear, booking → Completed and flat → Sold in one step; logged.

## 3K-D Booking file
- **JRN-254** Everything on one page
  - steps: Open Booking file on a demo booking with a loan, registration and handover.
  - expected: All sections present (flat incl. facing / corner, customer + co-applicants + KYC, price + three totals, plan + acceptance, bills & receipts summary, loan, signed & registration, possession & handover & snags, documents, timeline); figures equal the booking page.
- **JRN-255** Completeness meter
  - steps: Open a booking missing PAN verification and registration, with no loan.
  - expected: Meter shows the right N / M, lists "PAN not verified" and "Not registered" as links, doesn't count the loan; fixing one updates the meter at once.
- **JRN-256** Booking file PDF
  - steps: Download the staff and customer copies.
  - expected: Staff copy has every section incl. P5 mode marked "Internal"; customer copy has no P5 part; no "cash" word in either.
- **JRN-257** Filters
  - steps: In Bookings filter Not registered, Loan pending, Possession offered, Handed over, Open snags.
  - expected: Each returns exactly the matching demo bookings; the meter shows on each row; Customer 360 shows the same.

## 3K-E Reports, portal, proof
- **JRN-258** Three new reports
  - steps: Open Registration register, Loan pipeline, Possession & handover; export each to Excel and PDF.
  - expected: Figures match the booking files; each opens ≤ 300 ms server time; exports match the screen.
- **JRN-259** Portal shows status
  - steps: As the customer in the portal open the booking.
  - expected: Loan disbursement status, registration details and possession / handover status visible; no P5 part.
- **JRN-260** Nothing else moved
  - steps: Run equivalence and tieout on preview / medium / volume; full suites; perf.
  - expected: 0 differences in existing figures and three totals; loan tie-out law passes; 0 failed; budgets met.
