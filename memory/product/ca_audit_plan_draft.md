# CA Audit: orchestrator's DRAFT plan (not approved, NOT to be built)

Status: thinking notes, written while 3T builds, per the owner: "I've just given you this to think on while your builder is building. Do not rush."
- This becomes phase docs only after the owner discusses and approves it.
- Source requests: `queued_2026-11-24.md` §4 and §4a.
- Code inventory: explore, 2026-11-25. The gaps are listed at the end.

## 1. Intent, in one line
The CA sees, for any period, every rupee that came into the company's bank accounts on the Account side. That covers what it was for, which customer and flat it came from, which invoice it carried, the GST in it and the TDS cut from it, with each figure proven equal to the bank figures. P5 never appears.

## 2. Ground rules
- **Account only.** No P5 amount, count, bill, receipt or hint appears in any CA screen, PDF, Excel or Tally file. In the data, P5 = `payment_category: "Cash"` / mode CASH.
- **Received = actually in the bank,** under the canonical `services/definitions.received_on`:
  - a cheque or DD counts on its clearing day;
  - "Cheques in hand" sit on their own line;
  - bounced and reversed receipts never count as received.
- **Value per booking = Account amount + its GST = Total agreement value.** It already excludes P5.
- **Income in scope (owner):**
  - customer Account receipts, including home-loan disbursements;
  - project-loan disbursements received;
  - cancellation forfeits, as other income.
  - Refunds paid back on Account count as money out.
- **Out of scope (owner):** expenses, suppliers, contractors, FD interest, BG charges, and loan interest/repayments. Those are kept elsewhere.
- **Purely additive and read-only.** No existing figure, screen or the agreement gate changes.

## 3. The CA Book: 10 deep reports, like the Universal book in its own colour
Every report has:
- filters: FY / quarter / month / custom, multi-select project, tower and customer, bank account, and mode;
- figures that drill to entries, and entries that open their document (the invoice-cum-receipt PDF).
1. **Summary and seals.** Account value sold, invoiced, received in bank, GST, TDS, outstanding and project-loan money in.
   - Seals: "Bank check" (CA receipts = Bank-wise receipts) and "Invoice series unbroken".
2. **Sales register (Account).** Bookings in the period: customer, PAN (masked), flat, booking date, agreement / registration date, Account value, GST rate, Total agreement value, stamp duty paid. Cancelled bookings sit in a separate block.
3. **Receipts register.** Every Account receipt cleared in the bank: date, invoice number, customer, flat, mode, instrument, bank and cleared date. Home-loan receipts are flagged.
4. **Bank book (income side).** Per bank account, month by month: receipts in, refunds out and project-loan disbursements in. It carries the Bank-check seal.
5. **GST register.**
   - Invoice-wise: taxable value, CGST, SGST and IGST (if ever).
   - Rate-wise: 1 %, 5 % and 18 % on other charges.
   - Month-wise totals shaped for GSTR-1 / GSTR-3B, plus the invoice-series continuity check.
6. **TDS register (194-IA, now Form 141 / Form 132 from 1 Apr 2026).**
   - Per booking: whether TDS applies (consideration ≥ ₹50 lakh), TDS cut per receipt and certificate status.
   - Certificates pending more than 30 days are flagged.
   - This needs new fields (gap 1).
7. **Customer Account ledger.** Every customer: Account value → bills → receipts → balance, with drill-down to every document.
8. **Account outstanding and ageing.** 0–30 / 31–60 / 61–90 / 90+ days, by project, tower and customer.
9. **Refunds, forfeits and credit notes.** Refunds paid out from the bank, forfeit as other income, and waiver credit notes (CN series).
10. **Project-loan funds received.** Sanctions and disbursements into the bank, per project.

Optional, for the owner to decide:
- (a) A RERA 70 % account check: collections into each project's designated account against 70 %. Needs gap 5.
- (b) An "Invoice and receipt documents" annex that puts every PDF in one ZIP.

## 4. Two tabs
- **"In Audit"**: everything above.
- **"Left out"**: Owner and Super Admin only, section-wise, never exported, each line with its reason (uncleared cheques, bounced, reversed).
- **Owner to decide:** whether P5 appears here at all. Default: NOT shown.

## 5. Access
- **Inside the app:** Owner, Super Admin, and staff ticked under a new permission (view and export as separate ticks). No existing role gets it automatically.
- **CA access:**
  - The owner creates a "CA invite": name, period, expiry.
  - The CA opens a secret link and enters an access code. Later this moves to the CA's own phone + PIN login, together with the staff-access redesign.
  - The CA can only view and download.
  - Every page carries the watermark "Prepared for <CA name> · <period>".
  - Every open is logged, and the owner can revoke the access at any time.

## 6. Exports
- **CA Book PDF:** Royal style in its own colour, with the seals on the cover.
- **Excel workbook:** one flat sheet per register, with CA-friendly columns and no merged cells, so it filters easily. A GSTR-1 shaped sheet is included.

## 7. Tally (last pocket, "very professional, otherwise the whole ledger will get ravaged")
- **Format:** TallyPrime XML.
  - Sales vouchers for invoices, with CGST/SGST ledgers.
  - Receipt vouchers that use the bank ledger and the party ledger.
  - Credit notes.
- **Ledger-name mapping master,** filled once by the CA: party naming, bank ledgers, GST ledgers, the income ledger.
- **Duplicate safety:** a stable GUID/REMOTEID per document, so re-import alters the voucher and never duplicates it.
- **Export log** per document: pending / exported, plus an "only new since last export" mode.
- **Preview** before download: voucher count, totals equal to the CA Book, no P5.
- A test import is done by the owner/CA in their TallyPrime on a copy company first (human-required).

## 8. Gaps: new data needed (each its own small additive pocket)
1. TDS on a receipt: amount cut, challan / Form 141 acknowledgement, certificate (Form 132) received, and the file.
2. An optional customer GSTIN, and a stored place of supply (IGST path).
3. A GST split snapshot stored per invoice (taxable / CGST / SGST / IGST), so the CA figures never drift if a rate changes later.
   - Today it is recomputed at render time.
   - It must be backfilled for existing invoices with a proof that the values are identical.
4. An optional cheque deposit date.
5. A bank-account flag "RERA designated account (project …)".
6. A GST credit note when an issued invoice-cum-receipt is reversed or cancelled. Today the receipt is just marked Reversed.
7. An Account/P5 share on refunds (Account side only shown).
8. An optional stamp duty valuation field (the CA uses it for 43CA). Owner to decide.

## 9. Proof standard (as every pocket)
- Each CA figure is tied to the source:
  - receipts = Bank-wise receipts;
  - GST = Σ invoice GST;
  - outstanding = Account outstanding;
  - the invoice series has 0 gaps.
- Truth harness 0 differences on existing screens, tie-out 0, CI build clean.
- A P5-leak test: no P5 value or document appears in any CA output, including PDF text, Excel cells and XML.
- The downloaded PDF and Excel files are opened and checked. The other project left this untested.

## 10. Suggested pocket order (after the owner approves)
- **CA-1:** CA Book reports 1–5 and 7–10 on existing data, the tabs, internal access, PDF and Excel.
- **CA-2:** the GST snapshot, credit notes, customer GSTIN and place of supply.
- **CA-3:** TDS data and the TDS register.
- **CA-4:** CA invite, link, code and watermark.
- **CA-5:** Tally.

## 11. Questions for the owner, in simple words, when presenting
1. Should P5 be completely invisible, even in your private "Left out" tab?
2. Do customers cut 1 % TDS from Account payments and give you certificates? Should staff record it with each receipt?
3. Do you keep a separate RERA bank account per project? Should the book check the 70 % rule?
4. Does your CA use TallyPrime, and who will import the file?
5. Should cancelling a receipt create a GST credit note (the professional way), from now on?
