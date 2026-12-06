# Phase R0: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`. Money in whole ₹. All earlier journeys stay valid.

## R0-A Family
- **JRN-266** Add and remove family
  - steps: As admin open Family; search a customer by phone, then by flat number; Add; open Customer 360 for that customer; Remove (confirm).
  - expected: Member listed with bookings, added by / on; activity log has add and remove; Customer 360, customer cards and all figures look exactly as before.
- **JRN-267** Family helper
  - steps: Call the reporting helper / API for a family booking and a regular booking.
  - expected: Family = yes for the member's bookings, no for others; after removal, no.

## R0-B Project loans
- **JRN-268** Create a loan with schedule
  - steps: Add a loan: bank, account no., project, sanction ₹15,00,00,000, rate 10.5 % fixed, tenure 60 months, moratorium 12 months, EMI; upload a sanction letter.
  - expected: Schedule generated (12 interest-only / moratorium rows as the terms say, then EMIs); totals shown; logged.
- **JRN-269** Disbursements
  - steps: Add 3 disbursements (one to Tower A, two General) totalling ₹10,00,00,000; try one that exceeds the sanction.
  - expected: Disbursed ₹10 Cr, still to draw ₹5 Cr; the excess one warns; "Money from all sources" includes the ₹10 Cr.
- **JRN-270** Monthly tick and reminder
  - steps: Move a repayment's due date to 3 days from today; open Home; mark it done with a reference; set another due date in the past.
  - expected: Home shows "Project loan: ₹X due on D — not marked done"; after Mark done it disappears; the past one shows red as Late; notification sent; Roznamcha / collections unchanged.
- **JRN-271** Start fresh keeps loans
  - steps: Run Start fresh on a throw-away copy.
  - expected: Loans, disbursements and schedule are still there.

## R0-C Documents
- **JRN-272** Tax invoice-cum-receipt
  - steps: Set PAN and GSTIN in Settings; post a bank receipt of ₹5,00,000 on a v2 booking at 1 % that settles an account bill + its GST; download the document.
  - expected: One page; invoice no. `…/INV/2526/00001` (next in series); place of supply = project state; SAC 995411; taxable value + CGST 0.5 % + SGST 0.5 % = amount settled; amount in words; three totals; account balance; bank details; verify QR works; no "cash".
- **JRN-273** P5 receipt
  - steps: Post a P5-mode receipt of ₹2,00,000; download.
  - expected: One page; `P5/2526/00001`; hero amount + words; P5 bills settled; P5 bills raised · received · balance; no GST lines; no "cash".
- **JRN-274** Advance part
  - steps: Post a bank receipt larger than all account bills due.
  - expected: Invoice shows the settled bills and an "Advance received — inclusive of GST at x %" line with its taxable + GST split; totals equal the receipt.
- **JRN-275** Series never break
  - steps: Post 20 receipts at once across both servers (mixed P5 / bank); reverse two.
  - expected: Both series consecutive, no gaps or duplicates; reversed documents show "Cancelled — reversed on D (reason)" and keep their numbers.
- **JRN-276** Where to get them
  - steps: Download from the payment row, booking page, Customer 360; open the customer portal.
  - expected: Same document each time (same bytes); portal shows tax invoices; P5 receipts follow the visibility rule; classic receipt still available in Settings → Documents.
- **JRN-277** Nothing else moved
  - steps: Equivalence + tieout on preview / medium / volume; full suites; perf.
  - expected: 0 differences in existing figures; series audit clean; GST exact on every account receipt; documents ≤ 800 ms and ≤ 300 KB.
