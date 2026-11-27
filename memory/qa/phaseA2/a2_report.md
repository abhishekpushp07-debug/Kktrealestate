# Phase A2 — Customers (CUS-1…5) report

Golden rules (`memory/product/golden_rules.md`) re-read before and after every pocket. Every pocket is purely additive: Classic, Universal, Home, ledger, billing and GST are untouched, with no startup writes, no new cost and no live impact.

## P0 · FIN-5 "85/85" after one receipt (iteration 49 flake) — cause found, no code change
- **Cause.** The per-booking FIN rows are an in-process memo (`base.Memo`). The tester ran JRN-419 first, which touched `.py` files 3 times, and each touch reloads the backend. The next test then built FIN-5 for the first time in a fresh process.
- **Why the counts differ.** A first build after a process start has no warm rows, so it computes all 85. The memo keys FIN-3/FIN-5 rows by P5 visibility, so the first Account-only build is also all 85. A rerun in the same process found the rows warm and recomputed only 1 of 85.
- **Reproduced.** After `supervisorctl restart backend`, `test_tscheck_receipt_reflected_and_rows_header` failed twice: on the first run at the first cold report, on the second run at FIN-5. It passed on the third run. Day rollover, the stage-plan stamp and the 03:00 rebuild did not change between those runs.
- **Verdict.** This is not over-invalidation, so nothing was changed. The test's `rec ≤ 8` bound only holds in a warm process. A cold full recompute is the correct, safe result.

## P1 · Multi-section shell, ZERO Financials change (commit e2266db)
- **Meta.**
  - `sections` lists only built sections whose reports the viewer may open.
  - `reports` (FIN) is unchanged.
- **Routes.**
  - New aliases: `/api/powerful/{section}/{code}`, `…/drill` and `…/export/{fmt}`.
  - The old `/api/powerful/fin/FIN-n` routes are kept and delegate to the same code.
  - A wrong section returns 404.
- **Permissions.**
  - Entry to the Powerful area needs any Powerful report (project statement, outstanding or cancellations-refunds).
  - Each report keeps its classic permission: FIN = project statement or outstanding; CUS-1…4 = outstanding; CUS-5 = cancellations-refunds.
- **UI.**
  - Section switcher (Financials / Customers); the crown shows the section name.
  - Sapphire & silver section colour (`SECTION.cus`).
  - Drill and export call `/powerful/{sec}/{code}`; `/reports/powerful/FIN-n` is unchanged.
  - Saved views accept CUS codes; old FIN views restore unchanged.
- **Q-140 FIN golden** (`tools/fin_golden.sh`).
  - Captures 396 entries on one frozen copy of the preview data: meta, 9 filter sets × 5 reports, 13 drills × 2 filter sets, and PDF text + Excel cells. Each is captured as admin and as accounts.ao.
  - phase-a1-f vs phase-a1-f (noise run): 0 differences, 0 order-only lists.
  - phase-a1-f vs P1: **0 differences**. The only added field is `meta.sections` (×2 users).
  - It also shows 34–196 order-only lists. These are drill rows with equal sort keys whose order follows Mongo's natural order on that restore. Every value is identical.

## P2 · CUS-1 Customer 360 Statement Book (commit 61ba802)
- **Tabs.** Overview · Statement book · Customers · Directory · Insights.
- **Cubes.** Customers, Active bookings, Total due, Advance holders (count + ₹), Family customers.
- **Money.** All money is FIN-1's per-booking `money_of`, summed per customer. Regular comes first, then Family, each with its own block totals.
- **Ties inside the report** (all OK).
  - Total due = FIN-1 Balance due.
  - Advance held = FIN-1 Advance held.
  - Net position = FIN-1 Net position.
  - Regular + Family = all customers.
- **Cards.**
  - Three totals: Total deal, Agreement value, P5 mode. Total deal and P5 mode are full-access only.
  - P5 / Account / Other received vs due.
  - Plan bar (% billed, % received).
  - Agreement Signed/Pending, from the payment-plan acceptance.
  - KYC ✓/✗ with its status.
  - Timeline drill from `ledger_entries`. Account-only sees Account lines only, with its own running balance and no notes.
- **Rows open the right page.** Customer rows open `/customers/:id`; booking rows open `/bookings/:id?tab=ledger`.
- **Directory.** Phone is a tap-to-call link.
- **REQ-781 tie** (`tools/lab/cus1_tie.py`): **79 customers × 8 checks, 0 differences**, comparing CUS-1 against:
  - Customer 360 (billed, received + waived, due);
  - the classic customer-statement (bill, received, waived, balance);
  - the statement PDF, which shows the balance.
- **Statement Book PDF.**
  - Cover with cubes and filters, then contents with page numbers (two passes).
  - One customer per new page, Regular then Family.
  - Sapphire band; "Page x of y" and the filters on every page.
  - Preview data: admin 124 pages in 2.6 s; accounts.ao 90 pages in 1.5 s with no P5/Cash/Counter word.
- **More than 150 customers** (or `?background=true`): returns 202 plus a job in the existing `report_books` / `report_book_chunks` store.
  - The screen shows "Preparing N statements… x%", polls `/api/powerful/books/{id}`, then downloads `/file`.
  - The PDF itself is built in the existing export process.
- **Excel.** Summary (with the filter line), Customers, Blocks, Bookings.
- **Tests.** `tests/test_phase_a2_cus1.py`: 6 passed.
- **Wording fix in A1 export filter chips.** The `sales` chip said "Sale type"; it now says "Sales person". The `sales` filter holds sales-person ids. No FIN golden filter set uses it.

## P3 · CUS-2 Scorecard + CUS-3 Call List (commit 35cdb67)
- **CUS-2 scores and bands.**
  - "On time" is `definitions.bill_settle_days`, the classic payment-behaviour rule. For all 79 customers the on-time % equals the classic `payment-behaviour` report (tested).
  - Scores: A ≥ 90 · B 75–89 · C 60–74 · D 40–59 · E < 40 · Nothing due yet.
  - Classic labels: A = Prompt, B/C = Mostly on time, D/E = Often late.
- **CUS-2 contents.**
  - Bounces, approved waivers and reminders sent are counted per customer, with the last payment date.
  - Top & bottom 10.
  - Trend: on-time % at each of the last 6 month-ends, computed with `as_of` = that day, so only data dated up to it is used.
  - Broken promises cube: "Promise dates are not recorded yet".
- **CUS-3 built on FIN-3.** It reuses `fin3.build`: the same open bills, the same oldest-paid-first rule and the same P5 visibility.
  - Ties: Call-now overdue = FIN-3 Overdue; Σ card due = FIN-3 Total due; every booking with a due sits in exactly one band.
  - The Call-now tie is tested for admin and accounts.ao, with and without a filter.
- **CUS-3 bands.** Call now (overdue > 0) → This week (due within 7 days) → Watch (8–30 days), ranked by overdue then oldest bill.
  - **Deviation:** there is a fourth band, **Later**, shown only under All. It holds money due with no due date within 30 days, so that "exactly one band" holds. Preview data has 0 such bookings.
- **CUS-3 cards.**
  - Tap-to-call phone; what the call is about (the oldest overdue bill, else the next one).
  - Promise note (the `promise_to_pay.note`).
  - Last contact and next follow-up from the converted lead's follow-ups. When there are none it reads "No contact recorded".
  - Sales person.
- **Note on CUS-2 for Account-only users.** On-time % uses the classic definition, which counts both shares' bills and receipts. Only percentages and counts are shown, never a P5 amount or label. It is identical to what the classic behaviour report shows the same user.

## Root question (customer counts by visibility)
- Both books list the same **79 customers / 85 bookings** for admin and accounts.ao. The Account-only book is 90 pages instead of 124 only because the P5 columns and the P5 timeline lines are removed.
- `test_cus1_every_customer_for_both_visibilities` checks that the set of customer codes is identical across six places: screen, Statement Book PDF and Excel Customers sheet, each for admin and accounts.ao.

## P4 · CUS-4 KYC & Documents + CUS-5 Cancellations/Transfers/Refunds/Waivers (commit below)
- **CUS-4 checklist (per live booking).**
  - KYC verified.
  - PAN and Aadhaar files of every co-applicant (`services.kyc_files`). With no co-applicant recorded, the customer's PAN Card / Aadhaar Card Masters document counts instead (**deviation**: preview data has no co-applicants).
  - Every active Masters document type for customer or booking: Aadhaar Card, Agreement to Sale, Booking Form, PAN Card, Passport Photo.
  - The agreement paper, once the plan is accepted.
- **CUS-4 figures.** Complete % = present ÷ required. "Days pending" counts from the booking date. PAN / Aadhaar numbers are never read (the projection excludes the sealed fields).
- **Q-139 scan.** No full PAN and no 12-digit Aadhaar appears in any string value of CUS-1…5. Phone numbers are excluded from the scan.
- **CUS-5 sources.**
  - Cancellation and transfer rows are the classic `customers2.cancelled` rows, so the totals equal the classic cancelled-customers report. Tested: count, refunds owed, refunds paid, forfeited, transfers.
  - Waivers ₹ = waiver-register `approved_paise` (tested). The waivers tab needs `reports.waiver_register.view`.
  - Transfers read "Flat transfer (same customer)" and show from → to flat and By.
- **REQ-811 — which amounts are split by share in the recorded data:**
  - **Refund records:** split per share in the record. A row with a `bucket` belongs to that share only. Otherwise its `split` dict gives `{Cash, Account}`, and the Account-only viewer gets `split.Account`. Forfeiture rows carry no split, so they are hidden from Account-only.
    - accounts.ao: refunds owed 94122100 paise = ₹9,41,221; paid 15513900 paise = ₹1,55,139.
    - Admin: owed 280134100 paise = ₹28,01,341; paid 46541700 paise = ₹4,65,417.
  - **Cancellation record** (`received`, `refund_payable`, `deduction`): NOT split by share. Account-only gets no deal / received / forfeited / refund-owed / refund-paid keys on cancellation rows, and no Forfeited cube.
  - **Waivers:** the `target.share` is recorded. P5-share waivers are hidden from Account-only, and "P5" is removed from the target label.
  - **Transfers:** have no amounts.
- **Tests.** `tests/test_phase_a2_cus45.py`: 3 passed.
