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

## Correction inside P5 (root): CUS-2 and CUS-3 for viewers without P5 (A1 REQ-756)
- **CUS-2, without P5 access.** Every figure is computed on the Account share alone (`cus2.settle_days`):
  - on-time %, average days late, bills due and paid late come from Account bill lines (`account_demand_paise`) against Account paid-to-date (`account_paid_cum_paise`, oldest first);
  - bounces count Account receipts only;
  - waivers exclude P5-share waivers;
  - score and trend use the same Account-only rule.
- **CUS-2, full access.** Unchanged: it uses `definitions.bill_settle_days` and still matches the classic report (that tie test is admin-only).
- **Tests.**
  - `test_cus2_account_only_is_computed_on_account_lines_alone` recomputes bills due, on time, late, average days late and waivers from the database independently, for every customer.
  - `test_cus3_account_only_cards_come_from_fin3_account_lines` checks three things. First, every Account-only CUS-3 card's overdue, due and next due equal FIN-3's Account-only debtor row. Second, the oldest-bill age and "about" come from FIN-3's Account-only open bills. Third, the band follows from them.
  - Both pass.

## Deviations (accepted by root)
1. **CUS-3 "Later" band.** Shown under All only. It holds money due with no bill due within 30 days, so that every booking sits in exactly one band.
2. **CUS-4, no co-applicants.** With no co-applicant recorded, the customer's PAN Card / Aadhaar Card Masters documents count as the PAN / Aadhaar files.
3. **Seeded promise note.** There is no promise-note API, so the seed writes the note directly to the booking. It is tagged `tscheck-a2` and removed by `seed_a2_tester.py --purge`.
4. **CUS-5 for Account-only.** Cancellation amounts and forfeitures are hidden (the record does not split them by share).
5. **CUS-5 waivers.** P5-share waivers are hidden from Account-only viewers.

## P5 · Exports, freshness, leak scan and tie-out (commit below)
- **Exports.** Royal PDF and Excel for CUS-2…5, generic layouts in `export.py`. CUS columns that no row carries (amounts not sent to Account-only) are left out; FIN layouts are unchanged. Every page carries "Page x of y" and the filter line (checked for admin and accounts.ao).
- **REQ-813 freshness.** Every CUS build is cached on the shared data stamp, which moves on every audited write (receipt, bill, waiver, refund, cancellation, transfer, KYC, document). The money rows come from the ledger summary. `tests/test_phase_a2_fresh.py` passes, with no wait, for three writes:
  - a document upload moves CUS-4, and deleting it moves CUS-4 back;
  - a KYC status change moves CUS-1;
  - a receipt moves CUS-1 received and CUS-3 due by exactly 100000 paise = ₹1,000.
- **Q-138 / Q-139 leak scan** (`tests/test_phase_a2_leak_tie.py`). Checked for accounts.ao over JSON for 3 filter sets, the CUS-1 timelines, and PDF text + Excel cells for CUS-1…5:
  - **0** P5 hints;
  - **0** full PAN / 12-digit Aadhaar, also checked in the admin files.
- **Q-137 tie-out matrix.** Cells: all, project, two towers, and Regular / Family. Each cell is checked as admin and as accounts.ao. Paisa differences: **0**.
  - CUS-1 due, advance and net = FIN-1.
  - CUS-3 call-now = FIN-3 overdue; CUS-3 due = FIN-3 due.
  - The CUS-2/4/5 internal ties hold.
  - Customer 360, classic statement and statement PDF: `tools/lab/cus1_tie.py` found 0 differences over 79 customers × 8 checks.
- **REQ-814.** If a CUS tab fails, it reads "This report could not load — try again". FIN keeps its A1 copy.

## Files
- `backend/routers/powerful.py`
- `backend/reports_powerful/cus1.py`
- `backend/reports_powerful/cus2.py`
- `backend/reports_powerful/cus3.py`
- `backend/reports_powerful/cus4.py`
- `backend/reports_powerful/cus5.py`
- `backend/reports_powerful/export.py`
- `backend/tools/fin_golden.py`
- `backend/tools/fin_golden.sh`
- `backend/tools/lab/cus1_tie.py`
- `backend/tools/lab/seed_a2_tester.py`
- `backend/tools/lab/load_lab.py`
- `backend/tools/lab/ab_pool.py`
- `backend/tests/test_phase_a2_cus1.py`
- `backend/tests/test_phase_a2_cus23.py`
- `backend/tests/test_phase_a2_cus45.py`
- `backend/tests/test_phase_a2_fresh.py`
- `backend/tests/test_phase_a2_leak_tie.py`
- `frontend/src/pages/powerful/Cus1.jsx`
- `frontend/src/pages/powerful/Cus2.jsx`
- `frontend/src/pages/powerful/Cus3.jsx`
- `frontend/src/pages/powerful/Cus45.jsx`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `frontend/src/components/powerful/Exports.jsx`
- `frontend/src/components/powerful/Shell.jsx`
- `frontend/src/components/powerful/theme.js`
- `frontend/src/styles/powerful.css`

## P5 · Pooled quiet-window lab (Q-128 + Q-135), tag phase-a2 (6a8a727)
- **Arms.**
  - before = live baseline 45a4bc4, with no Powerful traffic (`--fin 0`).
  - after = phase-a2, with FIN-1…5 + CUS-1…5 as 20 % of report traffic (`--fin 20 --cus`).
- **Protocol.**
  - Volume DB copy (kkt_volume); 1 worker.
  - Each run = a 300 s step at 10 users, then one at 25 users; before/after runs alternate. 5 pairs (the script's cap).
  - Nothing else CPU-heavy ran during the lab. A leftover replica-set mongod and an old worktree were removed before it started.
  - The supervisor restarted all services once, at about 01:48. That killed run after-4 part-way, so it was discarded and re-run.
- **Raw data.** `memory/qa/phaseA2/lab/ab_{before,after}_{1..5}.json`; pooled table `lab/pooled.md`, from `tools/lab/ab_pool.py … all`.
- **CPU and errors** (per step, pooled):

| Users | Arm | Avg CPU | Errors / requests |
|---|---|---|---|
| 10 | before | 60 % | 3 / 12996 (0.02 %) |
| 10 | after | 60 % | 0 / 13006 (0.00 %) |
| 25 | before | 98 % | 563 / 20518 (2.74 %) |
| 25 | after | 102 % | 567 / 21732 (2.61 %) |

  - The errors at 25 users are 503 load-shedding, and they appear in both arms.
- **n ≥ 150 per screen per arm: met for every screen except four.**
  - book pdf: 58 / 51 at 10 users, 105 / 99 at 25.
  - booking pdf: 136 / 93 at 10 users.
  - write stage: 16–35.
  - universal: 211 / 156 at 10 users, fine.
  - These screens are rare in the mix. Reaching 150 would take about 15 pairs, and the script stopped at its 5-pair cap.
- **New screens (after arm only).**

| Users | Screen | n | p50 | p95 | p99 (ms) |
|---|---|---|---|---|---|
| 10 | powerful cus | 121 | 636 | 2040 | 2690 |
| 10 | powerful fin | 137 | 575 | 1910 | 2517 |
| 25 | powerful cus | 199 | 2346 | 5664 | 7483 |
| 25 | powerful fin | 211 | 2080 | 5996 | 8942 |

- **Existing screens worse than +10 % at p95 (pooled), reported as-is:**

| Users | Screen | before p95 | after p95 | Change | n before / after |
|---|---|---|---|---|---|
| 10 | bookings | 444 | 624 | **+41 %** | 532 / 498 |
| 10 | book pdf | 3804 | 4390 | +15 % | 58 / 51 (under 150) |
| 10 | v3 report | 559 | 638 | +14 % | 529 / 405 |
| 10 | universal | 1316 | 1460 | +11 % | 211 / 156 |
| 25 | booking | 1684 | 1894 | +12 % | 863 / 891 |

  - reports hub at 10 users is exactly +10 %.
  - Every other existing screen is within +10 % or faster. Examples: dues −20 %, home −11 % / −20 %, customer −16 % / −8 %.
- **Cause analysis: a control arm (2 extra runs) separates new code from the new screens' load.**
  - Control = phase-a2 code with NO Powerful traffic; table in `lab/pooled_control.md`.
  - **Bookings at 10 users is +56 % in the control too**, with no Powerful traffic at all. It is −4 % (after) and −12 % (control) at 25 users.
  - The bookings list route (`GET /api/bookings … view=compact`, `routers/bookings.py`) is byte-identical between 45a4bc4 and phase-a2.
  - Per-pair p95 at 10 users: before [414, 386, 425, 952, 444], after [516, 941, 491, 553, 761]. The two arms' spreads overlap, but after is higher in 4 of 5 pairs.
  - **This is not explained by code, and not proven to be noise.** It needs a profile of the 10-user bookings tail before anything is published.
  - In the control, v3 report at 10 users is +28 % and home +14 %. At 25 users both are faster than before: v3 −6 %, home −22 %.
  - At 10 users, after's p95 is higher than before's in several of 5 pairs for v3, universal, reports hub and book pdf. With only 5 pairs (2 for the control), this is not enough evidence to call it noise.
- **Verdict.** Q-128/Q-135 are **NOT cleanly met**. Bookings at 10 users is the one large, consistent over-budget screen, so a release decision should wait for its profile.

## P5 · Final gates at `phase-a2-final` (archive `/root/kkt_qa_archive/phase-a2/gates_final4`)
| Gate | Result |
|---|---|
| Harness golden vs phase-a1-f | 303 responses: 0 differences, 0 added fields (6 order-only lists) |
| FIN golden (Q-140) | 0 differences |
| Tie-out | 0 failed |
| Oldmodel | 8/8 PASS |
| CI build | CI BUILD CLEAN · served == fresh |
| Q-96 checksum | IDENTICAL before/after |
| Standalone full suite | 1 failed, 1379 passed, 14 skipped — the failure is the known Phase 3F baseline `test_f5_project_statement_needs_project` |
| Replica full suite | 3 failed, 1378 passed, 13 skipped — see below |

Replica failures, honestly:
1. `test_phase3f_engine::test_f5_project_statement_needs_project` — the known Phase 3F baseline.
2. `test_business_day::test_a_picked_date_is_kept` — 422 "Pick the discount reason": the test books a flat at a price it read earlier, and a parallel test re-priced that flat. The same failure was seen before A2 (`phase-a1/a1b_r1_gates/full_rs_run1.log`). It passes when run alone.
3. `test_phase_y::test_wizard_co_applicants_linked_on_letter_and_idempotent` — 500 on POST /bookings. Traceback (archived `test_logs/backend_1795849980.log.gz`): Mongo "Write conflict during plan execution" on `cache_stamps.update_one` (`services/stamps.bump`, called from audit). The error is labelled TransientTransactionError, but `uow.run` had already used up its retries (6 retries logged in that run). `stamps.py`, `events.py` and `uow.py` have not changed since `45a4bc4`, and A2 does not write money. This is an existing hot spot under replica-set parallel load. It passes when run alone. I have not fixed it, because A2 must not change write paths. Candidate fix for root to decide: move the stamp bump after the commit, or retry the bump alone.

Gate-run fixes made at the final tag (see `a2_final_fixes.md`): lint/format, the permission matrix and OpenAPI snapshots, audit exemption for the read-only `run_section`/`drill_section`, a CUS-2 list slice the business-day guard misread, and CUS-1 "Agreement value (Account + GST)" labels. Test isolation: the export-shutdown test spawns a server whose startup resets system role permissions, so it now holds `role_lock`. Without the lock, Account-only tests could see P5 for a moment; the product enforcement is unchanged. The KYC scan now ignores UUID digit tails, the P5 word scan ignores a flat literally named "P5", and the two multi-read tie tests plus the A2 money-writing freshness test now run `load_sensitive`.

Environment note: the pod restarted supervisor services about every 2 h (01:48, 04:02, 06:02). This killed two gate runs and one lab arm, which was re-run. Only complete runs are reported.

## A2-r1 (iteration 50 fixes) — tag `phase-a2-r1`
Golden rules re-read before and after.

1. **CUS-2 score drill (HIGH).**
   - `DrillBody.by` now accepts `score` and `cube`.
   - New `test_every_drill_by_the_screens_send_is_accepted` reads every `by:` value in `frontend/src/pages/powerful/*.jsx` and `components/powerful/*.jsx`, and fails if any is missing from the server pattern.
   - The audited values are: all, band, bank, booking, bucket, customer, day, flow, kind, mode, rate, score, tower, type and cube. All are accepted.
2. **Every cube drills (REQ-751).**
   - Each row now carries `k_cube`, the list of cubes it sums into, and the drill matches by membership. The `_d` cards show counts as plain numbers (fig kind "n").
   - **CUS-2:** Score A–E, plus On-time %, Average days late and Bounced cheques. The drill rows add up: Σ bills_due, Σ on_time, Σ late_days ÷ Σ late, Σ bounces.
   - **CUS-3:**
     - Call now: count and Σ overdue.
     - This week: count and Σ due-in-7-days.
     - Watch and Promises noted: counts.
   - **CUS-4:**
     - Complete %: Σ present ÷ Σ required over every booking.
     - Missing KYC and Missing documents: counts.
     - Average days pending: the average over the incomplete bookings.
   - **CUS-5:**
     - Cancellations and Flat transfers: counts.
     - Refunds owed and Refunds paid: Σ per cancellation for admin; for Account-only, Σ of the Account refund records.
     - Forfeited: admin only. Account-only gets 403.
     - Waivers ₹: Σ and count of approved waivers. Without `reports.waiver_register.view` the drill gets 403.
   - Tested for admin and Account-only. The Account-only drill rows are scanned for P5 and KYC.
   - **Found and fixed:** the Powerful cache key did not include waiver_register. A viewer without that permission could get a CUS-5 copy cached for a viewer who has it, waiver rows included. The CUS-5 key now includes that rule. FIN keys are unchanged.
3. **"Data" sheet on every Powerful Excel (A1 REQ-766 / A2 REQ-812).**
   - One row per detail row (the report's `items`), every column.
   - `_`/`k_` internal keys are dropped, dicts are spread into "key · sub" columns, and lists are joined.
   - No merged cells, autofilter over the sheet, header frozen at A2, ₹ cells as numbers with the ₹ format.
   - P5-stripped for Account-only, through the same `_strip_p5` as the screen.
   - **FIN proof:**
     - `tools/lab/xlsx_cmp.py` compared 40 workbooks: FIN-1…5 and CUS-1…5 × admin / Account-only × 2 filter sets, before and after. Result: **0 differences outside the new Data sheet** in cells, number formats, merges and freeze panes.
     - FIN golden before re-recording: 396 responses, 0 differences. The only additions were 20 × `xlsx.body.Data`, plus the 2 `meta.sections` already known from P1.
     - The FIN golden was then re-recorded at 6e42470. The old base is kept as `/root/kkt_golden/fin_base.pre_a2r1.json.gz`. Re-compare: 0 differences, 0 added fields.
4. **Leak scans.**
   - The CUS and FIN Excel scans already walk every sheet, so they now cover Data.
   - New Account-only tests scan every Data sheet (column names and cells) and every new cube drill, for P5 words/keys and full PAN/Aadhaar.
   - Tests: `tests/test_phase_a2_r1.py`, 6 tests.
5. The booking-save write path and the bookings list were not touched; they are the next pocket.

### A2-r1 gates (archive `/root/kkt_qa_archive/phase-a2/gates_r1`, `gates_r1b`)
| Gate | Result |
|---|---|
| Harness golden vs phase-a2-final | 304 responses: 0 differences, 0 added fields (8 order-only lists) |
| FIN golden | before re-recording: 0 differences; the only additions were the 20 Data sheets. Re-recorded at 6e42470, then 0 / 0 |
| Excel compare (`xlsx_cmp`, 40 workbooks) | 0 differences outside "Data" |
| Tie-out | 0 failed |
| Oldmodel | 8/8 |
| Q-96 | IDENTICAL |
| CI build | CLEAN; served == fresh |
| Standalone full suite, run 1 | 3 failed: the Phase 3F baseline; the OpenAPI snapshot (stale after the DrillBody change, now re-written and committed); `test_cus45_account_only_req811_and_no_p5` |
| Standalone full suite, run 2 (after the snapshot fix) | **1 failed, 1384 passed** (the Phase 3F baseline only) |

About the `test_cus45_account_only_req811_and_no_p5` failure in run 1:
- Account-only CUS-5 cancellation rows came back with money keys.
- It did not happen in two targeted parallel runs (this file plus the other Accounts-role tests, 19/19 each time), nor in the full run 2.
- The pattern matches the role race fixed at phase-a2-final: something gives the Accounts role back its P5 permission while an Account-only block is running.
- I have not found what restored it this time. The only other role writers I found (reseed tests and startup copies) are `load_sensitive` or work on DB copies.
- Server-side P5 enforcement is unchanged.
- This is an open flake for the retest to watch.

## Pocket R — release readiness
Golden rules re-read before and after each sub-pocket.

### R1 · The Account-only flake was a real P5 leak, and it is fixed (dbdffdf, 2aa1ada, 2c4f…)
- **The writer.** I turned on the Mongo profiler for `kkt_test.roles` during a full run. Server startups on the test DB rewrote every system role with `$set: {permissions: <code default>}` at 09:21:29, 09:22:38 and 09:25:35.
  - The rewrites come from `server._system_roles`, `seed_phase2` and `seed_phase5`.
  - The spawning test was `test_phase3i_noise_surfaces`: its module-scoped `second_server` starts before the function-scoped `load_sensitive` lock, so it ran alongside Account-only blocks.
- **The same thing happens in production.** An Owner can edit system-role permissions in Roles (only Super Admin is locked). Every restart or deploy then reset Accounts to the code default, which **put P5 back**. The pod restarts about every 2 h.
- **Fix.** New `rbac.sync_system_roles()` tracks `defaults_applied` per system role:
  - defaults the code adds are granted;
  - defaults the code drops are removed;
  - anything the Owner removed stays removed.
  - Super Admin stays locked to the code. On the first sync, the old rule (reset to the code) is applied one last time.
  - Startup, `seed_phase2` and `seed_phase5` all use it.
- **Immediate effect of a role change.** Powerful's VIEW dependency now re-reads `roles_version` on every request (`require_any(..., fresh=True)` → `deps.fresh_permissions`), instead of up to 2 s late per process.
  - The Powerful cache keys take the P5 flag, report scope, filters and, for CUS-5, waiver_register, all from those fresh permissions. So a role change gives a new key on the very next request.
- **Cache key audit.** The builders read three permission/visibility inputs:
  - `sees_p5` (all reports);
  - `report_scope_filter` (all reports);
  - `reports.waiver_register.view` (CUS-5).
  All three are in `_key`. The inner caches the builders call (`reports_v3` scope caches) return full-share rows that the builders then reduce, so no share-dependent result is cached under a share-less key.
- **Tests** (`tests/test_pocket_r1.py`):
  - Owner PATCH removes P5 → the very next FIN-1 and CUS-5 request (no sleep) is Account-only with no money keys. Restore → full.
  - The startup sync keeps the Owner's removal, grants a newly added default and drops a removed default.
- **Loop.** `test_cus45_account_only…` ran 50× inside a full-suite run (temporary `test_zz_r1_loop.py`, since deleted), with diagnostics on any miss:
  - before the fix: 50/50 loop passes, but the original test failed once again in its normal slot;
  - after the fix: **50/50 loop passes and the original passed**;
  - diagnostics file: no entries.
  - That run had 2 other failures: the Phase 3F baseline, and `test_phase3sb::test_real_project_waits_for_smoke`. The second appeared only in the two runs that included the loop file (test-order flake from the extra tests); it passes alone and in the normal suite.

### R2 · Booking-save 500 under concurrent saves (replica set, strict transactions)
- **Deterministic repro.** `tools/lab/save_race.py` sends N booking saves plus N receipts at once to one server on a throwaway replica set. `KKT_TXN_STRICT=1`, copied DB, run by `/root/r2_drill.sh`.
  - Before (dbdffdf): **8–10 × 500 out of 40 in every round** (3/3 rounds), and 13–14 × 500 out of 50 at N=25.
  - Traceback: "Write conflict" on the **tower/project unit-count doc** (`counters.apply_status_delta` in `create_booking`), plus the report stamp seen in the suite. Both are hot shared docs written inside every booking transaction; with retries exhausted (TXN_ATTEMPTS=4), the save aborted.
- **Fix** (no booking business logic changed). New `after_commit.at_commit(key, fn, item)`:
  - Both the report stamp (`stamps.bump`) and the display unit counts (`counters.apply_status_delta`) move **right after the commit**, before the response leaves (after-commit "core"), or by the transaction runner outside a request.
  - Exactly once; an aborted attempt's queue is dropped with it, so a retried transaction applies it once.
  - Outside transactions nothing changes.
  - The counts are display-only (projects/blocks/public site); money and ledger never read them.
- **After the fix:**
  - **0 errors in 3/3 rounds of 40 concurrent saves, and 2/2 rounds of 50 concurrent saves (25 bookings + 25 receipts)**. All 201.
  - Money and audit identical: every race booking in both arms has the same signature (agreement 4,00,00,000 paise = ₹40,00,000; Account 1,60,00,000 paise = ₹16,00,000; 2 ledger entries; audit `booking.create` + `demand.create`).
  - The race tower's unit counts match its flats exactly. The 5 mismatched blocks are pre-existing in the copied DB, identical in both arms.
- **Race drills in replica mode** (`tools/rs_targeted.sh`): `test_pocket_r2` (12 concurrent saves in one tower: all succeed, counts exact, stamp moves), `test_receipt_gapfree`, `test_phase_y`, `test_ttlcache_race`, `test_pocket_r1`, `test_phase_a2_fresh`, `test_phase5s_s4_stale_money` → **15 passed**.

### R1b · The first sync adopts the DB, with no reset (root question b)
- **Chosen:** the first sync no longer resets anything.
  - When a role has no `defaults_applied` yet, its baseline is the defaults the **live release 45a4bc4 shipped**, frozen in `services/rbac_baseline.py`.
  - The role keeps its DB permissions as they are, including any Owner edit made since the last restart.
  - It gains only defaults the code added since 45a4bc4 and loses only defaults the code dropped since then. Today both lists are empty: the current defaults equal live's for every system role.
  - Super Admin is locked to the code, as before.
- **Why:** the alternative ("reset to the code one last time") would have wiped, on billpe.com's first start, every system-role edit the Owner made since the last restart, including a P5 removal.
- **Test:** `test_first_sync_adopts_the_db_and_keeps_an_owner_edit`. Accounts with P5 removed and no `defaults_applied`, after sync: P5 still absent, every other permission unchanged.

### Root question (a) · Live 45a4bc4: are custom roles rewritten at startup? (code reading)
- Every startup writer that touches role permissions is `{"is_system": True}`-scoped: `server._system_roles` ($set), `seed_phase2` and `seed_phase5` ($set), and `owner_bootstrap` (Accounts `$addToSet demands.register.view`, plus a Site Engineer insert).
- `seed.py` inserts roles only into an empty DB. `seed_phase15` backfills only version/deleted_at. Demo refresh keeps `roles` (SETUP_COLLECTIONS).
- **The one startup step that touches any role:** `rbac.migrate_legacy_codes`.
  - It rewrites a custom role only if the role holds a **legacy coarse code**, expanded to the equivalent specific set.
  - The only legacy code that expands to P5 (`reports.cash_vs_account.view`) is `report.view`.
- So the workaround is **safe on live**: a custom role such as "Accounts (no P5)", built in Roles from specific codes, without `reports.cash_vs_account.view` and without the legacy `report.view`, is never rewritten at startup.
  - At request time P5 visibility is exactly `reports.cash_vs_account.view` in the effective set. `expand` is identity for specific codes, and export does not imply view.

### R3 · Bookings list p95 at 10 users: profiled on both versions
- **Method.** A lab-only wrapper (`tools/lab/r3_prof_app.py`, never shipped) runs the unchanged app with:
  - a pymongo command listener per request (Mongo command count and Mongo time);
  - per-request wall time and main-thread CPU;
  - event-loop lag (50 ms ticker), GC pauses by generation, RSS, process CPU.
- **Runs:** both versions under **identical traffic** (`--fin 0`), 10 users × 300 s, 3 alternating pairs. before = live 45a4bc4; after = 514eeb3. Same volume DB copy, quiet window. Archive `/root/kkt_qa_archive/phase-a2/r3`; analysis `tools/lab/r3_an.py`.

| `/api/bookings` list, 10 users | live 45a4bc4 | A2 514eeb3 |
|---|---|---|
| n | 285 | 318 |
| p50 / p95 / p99 ms | 54 / 424 / 1307 | 61 / **400** / 886 |
| Mongo commands per request | 10.9 | 10.8 |
| Mongo ms p50 / mean in the p95 tail | 16.5 / 329 | 17.7 / 230 |
| event-loop lag p95 / p99 / max ms | 52 / 163 / 426 | 50 / 160 / 457 |
| GC ms per 300 s run / gen-2 collections / worst pause ms | 6123 / 31.7 / 109 | 5861 / 30 / 103 |
| process CPU ms per request | 82.6 | 80.5 |

- **Finding:** the A2 code adds nothing to the bookings list.
  - Same query count, same Mongo time, same CPU per request, same loop lag and GC.
  - With the same traffic, A2's p95 is 6 % lower and its p99 32 % lower.
  - The +41 % in the P5 lab was not our code path. It is the tail of a 5-pair sample: before's per-pair p95 ranged 386–952 ms.
- No fix needed. The ≥15-pair pooled evidence is in R4 below, with per-pair spreads.

### R4 · Shortened pooled lab (root cap about 75 min): live 45a4bc4 vs phase-a2-rc, flagged screens only
- 8 alternating pairs, 10 users, 120 s each, identical traffic (`--fin 0 --focus`, writes 5 %). Volume DB copy, quiet window. Pair 1 used a book-heavy mix; pairs 2–8 a v3/hub-heavier mix; both arms of each pair ran the same mix. Data `memory/qa/phaseA2/lab_r4f/`.
- The earlier full-mix R4 runs (7 runs, `lab_r4/`) were stopped by the plan change and are not used.

| screen (10 users) | live n | live p50/p95/p99 | A2 n | A2 p50/p95/p99 | p95 Δ | live per-pair p95 | A2 per-pair p95 |
|---|---|---|---|---|---|---|---|
| bookings | 663 | 119/1425/1925 | 630 | 129/1416/2092 | -1 % | 914–1597 | 906–1971 |
| booking | 577 | 86/984/1643 | 642 | 71/1085/1733 | +10 % | 613–1583 | 633–1832 |
| v3 report | 426 | 198/1633/3109 | 415 | 198/1323/2349 | -19 % | 599–2675 | 460–2349 |
| universal | 392 | 784/2518/3584 | 410 | 738/2234/3269 | -11 % | 1485–3121 | 1442–3808 |
| reports hub | 441 | 1251/4276/5826 | 471 | 1109/3838/5168 | -10 % | 2519–6376 | 2225–6024 |
| book pdf | 297 | 2718/5476/6219 | 278 | 2450/4954/5641 | -10 % | 4048–6104 | 4205–5556 |
before: requests 8110, errors 18, cpu_avg 79 %
after: requests 8274, errors 13, cpu_avg 77 %

- **Honest read:**
  - Five of the six flagged screens are equal or faster on A2: bookings −1 %, v3 −19 %, universal −11 %, hub −10 %, book PDF −10 %. Every one has ≥ 150 samples per arm.
  - **booking (detail) is +10 %** at p95 (984 → 1085 ms, n 577/642), right at the threshold; its p50 is lower (86 → 71 ms). The A2 per-pair p95 range (633–1832) overlaps live's (613–1583).
  - With R3 (same Mongo count, CPU, loop lag and GC per request for the shared paths), I read it as tail spread, not added cost. I did not extend the run to settle it.
  - Errors are the lab's 503 sheds and 507 book-guards, both arms: live 18 / 8110 requests, A2 13 / 8274. CPU 79 % vs 77 %.

### R5 · Final gates at fb669bf (product code = phase-a2-rc 197caf2; after rc only two lab tools were reformatted)
Logs: `/root/kkt_qa_archive/phase-a2/gates_ready/`.

| gate | result |
|---|---|
| Full suite, standalone | 1387 passed, 3 failed. Then the 3 were re-run after the fixes below: 2 pass. Left: historic `test_phase3f_engine::test_f5_project_statement_needs_project` (known, on the baseline too, unrelated) |
| Full suite, replica set (KKT_TXN_STRICT) | Run 1 was cut at 92 % by a preview restart (16:11), so it was re-run in full: 1390 passed, 2 failed. Left: historic 3F, plus fuzz `POST /api/universal/books` 507 DISK_LOW (the disk guard, see below). Fuzz re-run on a fresh replica set after freeing disk: 2 passed |
| Harness golden vs phase-a2-r1 | 304 responses: 0 differences, 0 added fields (9 order-only lists) |
| FIN golden | 396 responses: 0 differences, 0 added fields (9 order-only lists) |
| Tie-out | 0 failed |
| Oldmodel | 8/8 |
| Q-96 | IDENTICAL before/after |
| CI build | CLEAN |
| Served == fresh | fb669bf · main.02fc5830.js both |
| Deployment check | PASS (warnings only: the existing guarded admin reseed and start-fresh, unchanged) |

**Fixes found by the gates (none of them touch product code):**
- **Format gate:** my R4 `--focus` edit to `tools/lab/load_lab.py` and `tools/lab/r3_prof_app.py` weren't ruff-formatted. Fixed in fb669bf.
- **Purge scan:** a leftover test tower `Own-T8991BB` (4 flats, no bookings, receipts or customers) from a test run that the 10:22 restart cut off. I removed it with the guarded hard purge, scoped to that one block id. A dry run before and after confirmed only test data, and the company scan is now empty.
- **Fuzz 507:** the replica copy plus the two lab worktrees took `/app`'s shared volume below the 1.5 GB book guard. The guard worked as designed. I removed the lab worktrees (R4 is done, and they can be recreated from the tags): 2.8 → 4.1 GB free.
- **Resource note for the owner:** the shared volume is 9.8 GB, with about 3.5 GB free during normal work. Gate runs need about 2 GB of it.

**Decision:** every gate is green apart from the historic 3F test, which is disclosed as in every earlier tag. Tagged `phase-a2-ready`.
