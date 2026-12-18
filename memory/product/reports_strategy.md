# Reports strategy — "the most magnificent reports a builder can have"

Status: DRAFT for owner approval (2026-11-22). No code until approved. Inputs: owner's 10 samples (8 reports + 2 documents), the existing Reports v3 engine (50 reports, 5 segments × 10), owner rules (HANDOFF §5, 3J v2 money model, P5 wording, three totals), owner decisions of 2026-11-22 (Family section, bank project loan, additive-only).

## 1. What the 10 samples taught us

| # | Sample | What it does well (keep) | What is wrong / missing (fix) |
|---|---|---|---|
| 1 | Veena Vatika Summary Report 30-09-2025 (company, 1 page) | Block rows: total / sold to Customer / sold to Family / remaining; sold value; "Work done" (= sold value × stage %: Aries 30 %, Aqua 80 %, Pearl/Olive/Marine 90 %); received through Self vs Home loan; cancellation to be refunded; dues (= work done − self − home loan − refunds owed); project-loan disbursements with dates; Family box; money from all sources = customers ₹80.20 Cr + family ₹30.6 L + bank loan ₹15 Cr = ₹95.51 Cr | 3 loan disbursements (₹2.5 Cr) not tied to a block (block rows sum ₹12.5 Cr vs total ₹15 Cr); no charts, trend, ageing, definitions; raw unformatted numbers |
| 2 | VV Summary from start to 31-08-2025 | Area sold 2,57,909 sq ft; selling price incl. maintenance + parking per block + flats sold; order raised % per block; received "account and cash" vs "loans against order raised"; family; project loan; net received ₹90.99 Cr | 201 flats here vs 204 in #1; an unlabelled ₹17,05,502; "Arise/Aries" spelling; text-only list |
| 3 | Mithilangan #2005 Project Payment Summary | KPI cards: flats total / booked / hold / unsold; agreement / order raised / cash / account / loan / dues left; tower-wise repeat | Dues ₹-1,703.8 L (advance shown as negative due); towers with 0 repeated as full blocks (wasted pages); all in lakhs |
| 4 | Mithilangan #5001 Inventory & Financial Analytics | BHK-wise (2/3/4 BHK) inventory + money, tower-wise lists under each card | BHK per-tower counts don't add up to tower totals; money only for Tower A; Cr and L mixed; negative dues |
| 5 | Company #5002 Financial Summary | Company KPI cards; BHK × project | Same as #4; projects with no sales clutter every card |
| 6 | Invoice (account payment) | Bill to / property / booking / payment history / totals / amount in words / signatures / terms | Not a GST tax invoice (no GSTIN, PAN, SAC, taxable value, CGST/SGST, place of supply, RERA no., invoice series); "null" floor / type / area / plan; receipt no. "N/A"; order raised ₹0 while ₹50 L paid; balance against agreement, not bills; 3 pages of white space |
| 7 | Receipt (P5 / cash payment) | Big amount + words; payment details; agreement / paid / balance; thank-you | No receipt number on the receipt; no booking no.; doesn't say which bills it settled or the balance per share; no verify code |
| 8 | #2003 Payment Dues List | Cards by project; customer rows: agreement / order raised / received / due today; subtotals; grand total | No ageing (how long overdue), last payment, next due, phone, P5 / Account split, follow-up status |
| 9 | #2004 Payment Method Analysis | Cash / RTGS-NEFT / Loan / Other per project + receipt list | Receipt no. "-" on most rows; no cheque / UPI split, cleared vs pending, monthly trend |
| 10 | #2006 Tower Complete Report | Tower summary cards + customer table (unit, type, agreement, order, cash, account, loan, due) for 100 flats | Every due negative; names with serial numbers glued on ("Sanjay Kumar 1"); unit codes A001…T005 inside Tower A; no floor / area / rate / stage / ageing; lakhs only |

No sample was repeated. The old app numbered reports in series (#2003–#2006 payments, #5001–#5002 analytics) — we keep a visible report code on every report.

## 2. Design principles (every report, no exceptions)
1. **One truth.** Every figure comes from the same ledger and money model as the screens; each report prints "Ties to ledger ✓" with the checks it passed. Two reports never disagree.
2. **Owner's words.** Total deal value · Total agreement value (Account + GST) · Total P5 mode · Bills raised · Received · Balance due · **Advance** (never a negative due) · Refunds owed. No "cash" word.
3. **Every page says what it is:** company, scope (filters in one sentence), as-of date and time, comparison period, page x of y, report code, verify QR.
4. **One money scale per view** (company in ₹ Cr, project in ₹ L, tables in exact ₹), switchable; never mixed on one card.
5. **Pictures first, then the table:** KPI cards with icon + change vs last period + tiny trend; donut (inventory), stacked bars (P5 / Account / Loan), waterfall (deal → billed → received → due), ageing heat-map (tower × days), stacking-plan colour grid, trend lines, funnel (leads).
6. **Click any number → the rows behind it → the booking.** On screen and in Excel (hyperlinks).
7. **Insights in sentences** at the top: e.g. "Collections ₹1.2 Cr this month, 14 % above last month"; "3 customers hold 40 % of overdue".
8. **Family customers always on their own pages** after regular customers, with their own totals and a Regular / Family / All total line.
9. **Empty is not shown.** Towers / projects with nothing to say collapse into one line ("Towers B–E: 500 flats, none booked").
10. **Print-perfect PDF:** cover, contents with page numbers, section dividers, bookmarks, landscape where wide, headers repeated on every page, no orphan rows. Excel: one sheet per section, frozen headers, totals, filters on.
11. **Fast:** every screen report ≤ 300 ms; the full universal book (100+ pages) builds in the background with a progress bar (target ≤ 90 s) and is streamed to download, **not stored** in File storage (5 GB, no deletion — books are regenerated on demand; only a small "book generated" log is kept).
12. **Additive only.** New reports, sections and documents are new modules on the existing engine; existing screens, figures and flows stay unchanged.

## 3. The Universal Report (one builder, every filter)
**Filters (all multi-select, "All" by default):** Project · Tower / block · Floor · Flat type (BHK) · Facing / corner · Flat status (Available / Hold / Booked / Completed / Cancelled / Landowner) · Customer type (Regular / Family) · Customer · Sales person · Broker · Lead source · Payment plan · Construction stage · Share (P5 mode / Account / both) · Payment method (P5 mode, bank transfer, UPI, cheque, home-loan disbursement, other) · Home-loan bank · Loan status · Registration status · Possession status · Booking date range · Receipt date range · As-of date · Compare with (last month / quarter / year / custom) · Due above ₹X · Overdue more than N days · Ageing band · Include cancelled (yes / no) · Group by (up to 5 levels) · Money scale. (Company filter added in Phase 4.)

**Sections (tick any; "Select all" = the complete book):**
1. Cover · 2. Contents · 3. Executive summary (12 KPI cards + 5 insights) · 4. Money from all sources (customers: self vs home loan, P5 vs Account; family; bank project loan) with waterfall · 5. Bank project loan (sanction, disbursements, interest, monthly repayment ticks) · 6. Inventory (donut, stacking plan per tower, BHK mix, area sold, unsold stock value, holds) · 7. Sales (by month, sales person, broker, source, discounts, cancellations, transfers) · 8. Construction & billing (stage % per tower vs bills raised; next stages expected) · 9. Collections (trend, by method, by share, cheques pending / bounced) · 10. Dues & ageing (heat-map, top 20, call status) · 11. Advances & refunds owed · 12. GST (by rate 1 % / 5 % / optional 18 %, by month, CGST / SGST) · 13. Home loans by bank · 14. Registration & possession · 15. Project → tower pages · 16. Customer pages (one per customer: flat, three totals, plan, bills, receipts, balance per share, ageing, loan; Regular first, then Family) · 17. Leads & pipeline · 18. Data quality & checks · 19. Definitions.

**The 5 universal reports = the builder with a ready-made selection:**
| Universal report | Starts with |
|---|---|
| Finance book | sections 3, 4, 5, 9, 10, 11, 12, 13 |
| Inventory book | 3, 6, 7 (units), 15 (inventory view) |
| Whole-project book | 3–15 for one project, then 16 |
| Whole-company book | 3–14 across all projects, project comparison, then 15 per project |
| Customer book | 16 for the chosen customers (one, a tower, or all), each from a new page |

## 4. New foundations the reports need
- **Family section** (left drawer): search, add / remove customers; reports separate them automatically.
- **Bank project loan** (left drawer → Finance): loans (bank, sanction, rate), disbursements (date, amount, block or "general"), repayment schedule, monthly "repayment done?" tick with a Home reminder when not ticked.
- **Documents (new templates, old ones stay available):**
  - **Account payment → GST tax invoice-cum-receipt:** company GSTIN, PAN, RERA no., address; invoice no. on its own consecutive series per year (GST needs no gaps); customer, booking, flat (floor, type, saleable area); SAC 995411; taxable value; CGST + SGST split (1 % = 0.5 + 0.5; 5 % = 2.5 + 2.5); which bills it settles; balance per share; amount in words; bank details; verify QR; one page.
  - **P5-mode payment → P5 receipt:** its own number series; big amount + words; bills it settles; P5 balance; no GST; verify QR; one page.
  - Company PAN added to Settings (missing today).

## 5. 100 reports in 10 batches (50 exist today and get the new design; 50 new)
| Batch | Theme | Reports |
|---|---|---|
| R1 | Universal + your samples, done right | Universal builder · Finance book · Inventory book · Project book · Company book · Customer book · Company summary (VV #1/#2 done right) · Tower complete (#2006) · Payment dues list (#2003) · Payment method analysis (#2004) |
| R2 | Finance deep | Money from all sources · Collections trend (day / week / month) · GST register (rate, month, CGST/SGST) · Advances & refunds owed · Cheques in hand & bounced · Bank-wise receipts · P5 vs Account position · Cash-flow forecast (12 months from plans + stages) · Project-loan statement & repayment calendar · RERA 70 % account report (70 % of account receipts to the RERA account) |
| R3 | Inventory | Inventory with stacking plan · BHK mix · Floor & facing premium analysis · Unsold stock value · Holds & expiry · Area sold & realised rate · Parking · Landowner / masked units · Price history · Days unsold |
| R4 | Customer | Customer statement book · Ageing & call list · Payment behaviour score · KYC & document completeness · Family customers · Home-loan customers · Registration status · Possession & handover · Cancelled & transferred · Customer contact log |
| R5 | Project & construction | Construction vs billing · Stage bills by tower · Next demand forecast · Tower comparison · Project income position (deal vs billed vs received vs to come) · Milestone timeline · Stage delay impact on collections · Project snapshot one-pager · Project vs project · Work done (stage %) register |
| R6 | Sales & team | Booking register · Monthly sales · Sales-person scorecard · Broker scorecard · Discount register & approvals · Source performance · Agreement status · Cancellation analysis · Sales velocity · Target vs achieved |
| R7 | Leads / CRM | the 10 lead reports in the new design |
| R8 | Compliance & audit | RERA quarterly progress · GST filing helper · Invoice / receipt series gaps · Documents issued register · Price change log · Waivers & credit notes · Activity log · Data quality · User activity · TDS (Phase 6) |
| R9 | Owner & management | Owner's daily brief · Weekly brief · Monthly board pack · Year-on-year · KPI scorecard · Exceptions & alerts · Top risks · Collections vs target · Inventory value position · "What changed since last month" |
| R10 | Company (after Phase 4) | Group consolidated · Company comparison · Company league table · Inter-company view · and the company versions of R1–R9 headlines |

## 6. Order of work (proposal)
1. Finish 3S (storage safety) → owner deploys 3J + 3S.
2. 3K Booking completeness (loan file, registration, possession — sections 13–14 need it).
3. R0 foundations: Family section, Bank project loan, new GST invoice-cum-receipt and P5 receipt, report design system (cards, charts, PDF book engine with cover / contents / bookmarks, Excel workbook, insights, drill-down).
4. R1 → R10, one batch of 10 at a time; each batch tested independently (figures tie to ledger, ≤ 300 ms, PDF / Excel perfect) before the next.

## 7. Quality bar per report (acceptance)
Ties to ledger (0 differences) · every filter works alone and combined · ≤ 300 ms on 1,500 bookings · picture + table + Excel + PDF · page header / footer complete · no "cash" word · no negative due · Family on separate pages · empty sections collapse · readable at a glance by a non-accountant.
