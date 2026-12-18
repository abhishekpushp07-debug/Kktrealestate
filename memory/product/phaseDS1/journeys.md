# Phase DS1 journeys (big connected test data on preview)

- id: JRN-701
  steps: log in on preview with the TEST company code, the owner's phone and PIN; open Home
  expected: Home shows "TEST Sunrise Infra" with 5 projects, bookings, collections and outstanding figures; no KKT project, customer or P5 wording appears anywhere; wording says "Cash"

- id: JRN-702
  steps: as the TEST owner open Projects, then each project's towers
  expected: 5 projects, 4 towers each (20 total); every tower shows its floor count between 15 and 20, and flats per floor between 4 and 6

- id: JRN-703
  steps: open each tower's construction progress
  expected: the 20 towers sit at clearly different stages, from "not started" to "ready for possession" (at least 7 distinct stage bands); each completed stage carries a date after the one before it, and none is in the future

- id: JRN-704
  steps: pick any 10 booked customers across projects; open each customer's timeline and ledger
  expected: each shows lead → site visit(s) → booking → bills → receipts in date order; the booking is on or after the last visit; every bill is on or after both its booking and its stage completion; every receipt is on or after the booking

- id: JRN-705
  steps: open the customer list and the leads list as the TEST owner
  expected: exactly 200 booked customers; about 60 more leads that never booked, in states lost, follow-up pending and visited-not-booked

- id: JRN-706
  steps: open bookings that have the special cases: a bounced cheque, a cancellation, a home loan, TDS, a broker, a cash component over ₹2 lakh, a discount, a waiver
  expected: each case exists and reads correctly. The bounced cheque is reversed, then paid again later. The cancelled booking frees its flat, and its refund is dated after the cancellation. Loan disbursements show as bank receipts. TDS shows only where the agreement value is ≥ ₹50 lakh. The broker commission shows. The ₹2 lakh band warning shows. The discount and the approved waiver show.

- id: JRN-707
  steps: compare Home totals with Collections (Bank-wise + Cash), Outstanding, Dues & Ageing and the customer ledgers for the TEST company
  expected: all agree to the rupee (₹0 difference); every overdue figure matches the bills still unpaid past their due date

- id: JRN-708
  steps: run story_logic_check --company <TEST code>
  expected: 0 violations; 0 future dates

- id: JRN-709
  steps: run the seeder a second time on the finished data
  expected: it reports "nothing to add"; all counts unchanged; 0 duplicates

- id: JRN-710
  steps: try to run the seeder against KKT (KK0001), and against a tester company that already has data (TS7101)
  expected: both refused before any write, each with a clear reason

- id: JRN-711
  steps: compare KKT and every other company before vs after the seed (counts, document hashes, KKT Home / Collections / Outstanding figures); log in as admin@kkt.in
  expected: 0 changes; KKT looks exactly as before

- id: JRN-712
  steps: log in as each of the 5 TEST staff (2 Sales, Accounts, Project Admin, view-only) with code + phone + PIN
  expected: each logs in and sees only what their role allows inside the TEST company; the view-only user cannot save anything

- id: JRN-713
  steps: scan the TEST company's number series (booking, receipt, tax invoice, demand, visit)
  expected: booking, receipt and tax-invoice numbers run without gaps; any demand or visit gap is listed in the report with its cause
