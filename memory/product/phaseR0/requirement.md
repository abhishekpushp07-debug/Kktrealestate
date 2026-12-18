# Phase R0: Report foundations — Family, Bank project loan, Elite invoice & P5 receipt

Version: phase-R0 (2026-11-22). Part of the approved reports strategy (`../reports_strategy.md` §4, §6). Owner 2026-11-22: strategy approved; account payments get a GST tax invoice-cum-receipt and P5-mode payments a P5 receipt, each on its own number series; reports first, 3K after; not deploying yet; full authority, no questions; "do not mess with the existing code" (additive only). Locked rules: HANDOFF §3 §5 §10, 3J v2 money model, P5 wording, three totals. Visual direction (approved by orchestrator under owner's authority): `https://static.prod-images.emergentagent.com/jobs/29125d6a-bf9d-45bd-afc9-2cbd34ceff93/images/93defc9557c835bdc6f025f967fbd28e10ec7c848c7ae3f6868db9244c10a612.jpeg` (tax invoice-cum-receipt), `https://static.prod-images.emergentagent.com/jobs/29125d6a-bf9d-45bd-afc9-2cbd34ceff93/images/6d21dad14a3e39adfe8693f7c44dfa4bd5a5a43b3335c8616e36917fc0ac801d.jpeg` (P5 receipt). Mockup numbers are illustrative only.

## Goal
Give the reports the data and the look they need, without touching existing behaviour: a Family list, a Bank project-loan reminder ledger, and two elite one-page payment documents with their own number series.

## Functional requirements

### R0-A Family (related-party customers)
- REQ-472 [always] The left drawer shall have "Family" (owner / admin / finance roles) listing family members: customer, phone, bookings (project · flat), added by, added on, note.
- REQ-473 [event] When the user searches any customer (name, phone, customer code, booking no., flat) and taps Add, the customer becomes a family member at once; Remove asks to confirm; both are in the activity log.
- REQ-474 [always] Family membership shall live in its own collection with add / remove history; existing customer records, cards, screens and figures shall not change.
- REQ-475 [always] A single reporting helper shall answer "is this booking / customer Family?" (current membership) for every report from R1 on.

### R0-B Bank project loan (builder's construction finance — reminder ledger)
- REQ-476 [always] The left drawer shall have "Project loans" (finance permission): a loan has bank, branch, loan account no., project (or "All projects"), sanction amount, sanction date, interest % p.a. (fixed / floating), tenure months, moratorium months, repayment type (EMI · principal + interest · interest-only then bullet · custom), sanction letter upload, notes.
- REQ-477 [always] Disbursements: date, amount, tower / block or "General", reference, note; total disbursed and "still to draw" (sanction − disbursed); warn when disbursed would exceed sanction.
- REQ-478 [always] Repayment schedule: generated from the terms (EMI formula, moratorium) or entered by hand; each row has due date, amount (principal / interest split where known), status Due / Done / Late; "Mark done" records paid on, amount, reference — the monthly tick.
- REQ-479 [event] From 5 days before a repayment is due until it is marked done, Home shall show "Project loan: ₹X due on D — not marked done" (red once overdue) and owner / admin get a notification.
- REQ-480 [always] "Money from all sources" = customer receipts (P5 mode, Account, home-loan disbursements) + family receipts + project-loan disbursements; repayments are reminders only — they never enter Roznamcha, collections, outstanding or any customer figure.
- REQ-481 [always] Project loans are in the activity log, permissions, backups and exports, and are NOT removed by Start fresh.

### R0-C Elite payment documents (new templates; the classic receipt stays available)
- REQ-482 [always] Settings → Company shall add PAN, state (derived from GSTIN, editable), SAC (default 995411), invoice number format (default `{PREFIX}/INV/{FY}/{SEQ}`) and P5 receipt number format (default `P5/{FY}/{SEQ}`).
- REQ-483 [always] Every new receipt shall get a document number from its share's own series: payment method "P5 mode" → P5 receipt series; every other method → tax invoice series. Series are consecutive per financial year, never reused, gap-free; the existing internal receipt number stays on the payment and is printed small as "Ref".
- REQ-484 [always] The tax invoice-cum-receipt shall show on one page: company (logo, name, address, GSTIN, PAN, RERA no.), invoice no. + date, place of supply (project's state), billed to (name, phone, address, PAN), property (project, tower, flat, floor, type, saleable area, booking no.), "Bills settled by this payment" (description, SAC, taxable value, CGST, SGST, total), any advance part shown as "Advance received — inclusive of GST at x % (taxable ₹a + GST ₹b)", amount received in figures and words, payment method + reference, the three totals and account balance due, bank details, verify QR, authorised signatory.
- REQ-485 [always] CGST and SGST shall each be half of the GST in whole rupees (CGST = GST ÷ 2 rounded half-up, SGST = GST − CGST), so CGST + SGST equals the GST billed to the rupee.
- REQ-486 [always] The P5 receipt shall show on one page: company, P5 receipt no. + date, received from, property, hero amount in figures and words, "Payment mode: P5 mode", bills settled (instalment, due date, amount), P5 bills raised · P5 received · P5 balance, verify QR, signatory, thank-you line; no GST lines; no "cash" word.
- REQ-487 [unwanted] If a receipt is reversed, then its document shall show "Cancelled — reversed on D (reason)" and keep its number (no reuse, no gap).
- REQ-488 [always] Both documents shall be downloadable from the payment row, booking page and Customer 360; the customer portal shows the customer's tax invoices, and P5 receipts follow the existing document-visibility rule for the P5 part.
- REQ-489 [always] The documents shall use one reusable "Elite" print style (ivory paper, midnight-navy / emerald and champagne-gold accents, faceted-diamond emblem, serif headings + tabular sans numerals, embedded subset fonts) that R1 reports reuse.
- REQ-490 [always] Documents are generated on demand (same bytes every time for the same data) and are not stored in File storage.

## Quality requirements
```
Q-75  Tag: Docs.SeriesIntegrity
      Scale: gaps, duplicates or reused numbers in the invoice and P5 receipt series (incl. under 20 concurrent receipts across 2 servers and reversals)
      Meter: race drill + series audit in tieout
      Must: 0
      Plan: 0
Q-76  Tag: Docs.GSTExact
      Scale: invoices where taxable + CGST + SGST ≠ the account amount settled, or CGST + SGST ≠ GST billed, by ≥ ₹1
      Meter: every account receipt on preview / medium / volume
      Must: 0
      Plan: 0
Q-77  Tag: Docs.Speed
      Scale: p95 ms to render one document; file size
      Meter: perf tool, 100 documents
      Must: ≤ 800 ms, ≤ 300 KB
      Plan: ≤ 400 ms, ≤ 150 KB
Q-78  Tag: Data.NoChange
      Scale: differences in any existing figure, screen or report after R0
      Meter: equivalence on preview / medium / volume
      Must: 0
      Plan: 0
```

## Non-goals
Expense accounting · loan interest accrual in income figures · e-invoicing (IRN / IRP) · changing the classic receipt · reports themselves (R1).
