# Phase 3K: Booking completeness — loan, registration, possession, one booking file

Version: phase-3K (drafted 2026-11-21, while 3J closes). Feature: F-63, F-64, F-65, F-66 (see `../overview.md`). Locked rules: `/app/memory/HANDOFF.md` §3, §5, §10 and the 3J v2 money model (`../phase3j/requirement.md`) stay unchanged. Owner 2026-11-21: "I hope booking does have the project, customer, flat code, flat floor, etc., basically all the logical things. Probably I have not even named everything … You are working in deep, right, after thinking." Orchestrator review found the booking already holds project / tower / flat / floor / type / saleable area / parking / customer + co-applicants + KYC / sales person / lead / broker / plan + acceptance / agreement signed + revisions / cancellation / transfers / price snapshot + three totals; missing for a complete Indian real-estate booking: home-loan file, agreement registration, possession & handover with snags, facing / corner on the booking, one place that shows the whole file.

## Goal
Every booking becomes a complete, auditable "booking file": who, what flat, what price, how it is being paid (incl. the bank loan), when the agreement was signed and registered, and when the flat was offered and handed over — on one screen and one PDF, with a completeness meter that tells staff exactly what is still missing.

## Functional requirements

### 3K-A Home-loan file (per booking, optional)
- REQ-442 [optional] Where the customer takes a home loan, the booking shall hold one loan file: bank (from a Banks master, add-on-the-fly), branch, loan account number, contact person + phone, sanction amount (₹), sanction date, sanction letter (upload, Emergent Object Storage), status Applied / Sanctioned / Disbursing / Fully disbursed / Rejected / Withdrawn, notes.
- REQ-443 [always] Disbursed so far shall be the sum of cleared receipts on that booking with payment method "Loan disbursement" (no separate typing); "Still to come from bank" = sanction − disbursed (never below ₹0; if disbursed > sanction show "Disbursed above sanction by ₹X").
- REQ-444 [always] Loan disbursement receipts go to the Account share (as today); the loan file never changes allocation, bills or the three totals.
- REQ-445 [event] When a loan file moves to Sanctioned, the system shall offer the bank letters: "No objection / permission to mortgage" and "Demand letter to bank" (current Account dues addressed to the bank, with the loan account number), from the document templates, never showing the P5 part.
- REQ-446 [unwanted] If the sanction amount is more than the Total agreement value, the system shall warn "Sanction is above the agreement value" (save allowed).

### 3K-B Agreement registration
- REQ-447 [always] The booking shall hold registration: registered on (date), document / registration number, sub-registrar office, stamp duty ₹, registration fee ₹, paid by (Customer / Builder / Shared), registered document upload, notes; separate from "Agreement signed".
- REQ-448 [unwanted] If the registered-on date is before the agreement-signed date, before the booking date, or in the future, the system shall refuse it with the reason; corrections are logged like signed-date corrections.
- REQ-449 [always] Stamp duty and registration fee are recorded facts, not bills; they never change the three totals unless the user adds them as a charge by hand (existing other-charges flow).

### 3K-C Possession & handover
- REQ-450 [event] When the user marks "Possession offered" (date; allowed once the tower's construction is 100 %), the system shall generate the "Possession offer letter" (template) and show the offered date on the booking and the portal.
- REQ-451 [always] The handover form shall record: handed over on, keys handed (count + note), electricity and water meter readings, documents handed (checklist from a master: e.g. allotment letter, registered agreement copy, NOC, warranty, society forms), photos (Object Storage), customer acknowledgement (name + date).
- REQ-452 [always] Snags shall be service requests of category "Snag" linked to the booking (existing support module), each Open / Fixed / Waived; the handover form shows open snags.
- REQ-453 [unwanted] If there are open snags, money due, or pending cheques at handover, the system shall show them (money / cheques block as today's "Complete" does; open snags warn and need a reason to proceed).
- REQ-454 [always] Completing the handover uses the existing complete-booking path (booking → Completed, flat → Sold) in the same transaction, so there is one way to finish a booking.

### 3K-D One booking file
- REQ-455 [always] The booking page shall show the flat's facing and corner flag next to project / tower / floor / flat / type / saleable area.
- REQ-456 [always] The booking page shall have a "Booking file" view with sections: Flat · Customer & co-applicants & KYC · Price (snapshot + three totals) · Payment plan & acceptance · Bills & receipts summary · Loan file · Agreement signed & registration · Possession & handover & snags · Documents generated · Timeline (activity log).
- REQ-457 [always] A completeness meter shall show "Booking file N / M complete" with each missing item as a link (e.g. "PAN not verified", "Plan not accepted", "Agreement not signed", "Not registered", "Loan file: sanction letter missing", "Nominee missing"); items that don't apply (no loan) are not counted.
- REQ-458 [always] "Download booking file" shall produce one PDF of the whole file for staff (incl. P5 mode, marked "Internal"), and a customer copy that follows the document visibility rule (no P5 part).
- REQ-459 [always] Bookings list and Customer 360 shall show the completeness meter and filters: Not registered · Loan pending · Possession offered · Handed over · Open snags.

### 3K-E Reports, portal, proof
- REQ-460 [always] Three new reports in the Reports hub: Registration register (registered / signed-not-registered / not signed, stamp duty and fee totals), Loan pipeline (by bank: files, sanctioned, disbursed, still to come, status), Possession & handover (offered, handed over, open snags, days since offer) — each ≤ 300 ms p95, with Excel / PDF export and the three totals where bookings are listed.
- REQ-461 [always] The customer portal shall show the customer's loan disbursement status, registration details and possession / handover status (no P5 part).
- REQ-462 [always] All new fields are in the activity log (who / when / before / after), respect permissions (sales.booking.edit for loan / registration; a new "handover" permission for possession and handover), and are included in exports, backups, Start fresh (removed with bookings) and the demo story.
- REQ-463 [always] The demo story shall include: 3 loan files (sanctioned + disbursing with 2 disbursements, fully disbursed, rejected), 4 registered agreements, 2 signed-not-registered, 2 possession offered, 1 handed over with snags fixed, 1 with an open snag.

## Quality requirements
```
Q-69  Tag: Data.BookingComplete
      Scale: demo bookings whose completeness meter disagrees with the actual missing items
      Meter: integrity check recomputes every meter
      Must: 0
      Plan: 0
Q-70  Tag: Money.LoanTieOut
      Scale: loan files where Disbursed so far ≠ Σ cleared Loan-disbursement receipts
      Meter: tieout law
      Must: 0
      Plan: 0
Q-71  Tag: Perf.NewReports
      Scale: p95 ms of the 3 new reports and the booking file view, Elite shape
      Meter: tools/perf_budget.py
      Must: ≤ 300 (reports), ≤ 200 (booking file view)
      Plan: ≤ 200 / ≤ 150
Q-72  Tag: Money.NoChange
      Scale: differences in any existing figure / three totals before vs after 3K
      Meter: equivalence on preview / medium / volume
      Must: 0
      Plan: 0
```

## Non-goals
Bank API integrations · e-stamping / e-registration integrations · charging stamp duty automatically · TDS (Phase 6) · broker commission (Phase 7) · company scoping (Phase 4) · any change to the 3J money model.
