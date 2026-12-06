# Phase A2: Powerful Reports · Customers (CUS-1 … CUS-5)

Version: phase-a2

## Goal
The owner opens Reports → Powerful → **Customers** and gets five royal, tabbed, jewel-themed reports in **Sapphire & silver**. They use the same shell, filters, drills, saved views and Royal PDF/Excel as Financials. Every money figure equals Financials and the classic statements to the paisa. Every row opens its customer or booking.

Nothing that exists today changes:
- Financials FIN-1…5 stay as built and accepted;
- the classic reports and Universal stay unchanged;
- data and figures stay unchanged.

## Owner words
- 2026-11-27 (night): "Build the next five reports also, so in the morning I will see all ten reports at once … small pockets, the perfect pockets, so that each pocket doesn't interfere with others. Do not rush … plan the best, then execute … be sensitive to what we have built."
- The plan he approved: `reports_plan_v3.md` §2 (anatomy), §3 CUSTOMERS table, §5 build order ("Then Customers → …, one section per pocket").
- Still in force from A1:
  - "Staff who are not allowed to see P5 → Account figures only."
  - Universal stays untouched.
  - Golden rules: `golden_rules.md`.

## Sources
- `reports_plan_v3.md` §2–3: the anatomy and the CUS-1…5 table.
- Gallery v3 and `jewel_themes.md`: the look and the jewels.
- `phaseA1/requirement.md`: REQ-744…757 and REQ-765…768 (shell, filters, phone, segment cards, tables, drills, jewels, meaning colours, P5 visibility, honest "no data", exports, read models, nothing-old-changes). **They apply to every CUS report unchanged.** This file only adds what is specific to Customers.

## Facts the build must respect (found in the code, 2026-11-27)
- **Promises:** a promise is only a free-text note (`bookings.promise_to_pay.note`). No promise date, promised amount or broken-promise flag is recorded.
- **Last contact:** this exists only as follow-ups on the customer's converted lead (`leads.follow_ups`, `next_follow_up_at`). There is no contact log on the customer.
- **Reminders sent:** these exist in `db.reminders`.
- **Transfers:** a transfer moves a flat within the same booking and customer (`bookings.transfers[]`). There is no from-customer or to-customer.
- **Cancellations:** these record "by" (who cancelled) but no separate approver. Refunds (`db.refunds`) and waivers (`db.waivers`) record "approved by".
- **KYC:**
  - `customers.kyc_status`;
  - PAN and Aadhaar files per applicant (`kyc_files`);
  - generic documents per Masters document type (`db.documents`);
  - the agreement paper (3A);
  - a signed agreement (`plan_accepted_on`).
  - There is no built-in "photo" field. A photo exists only if Masters has a document type for it.
- **Family:** Family comes from `family_members`. "Customer type" is derived from it.
- **The shell is FIN-specific today:**
  - `routers/powerful.py`: the `/fin/{code}` route, the `ViewBody` pattern `^FIN-[1-5]$` and the `DrillBody` enum;
  - `export.py` layouts;
  - `PowerfulReports.jsx` TABS/VIEWS;
  - `Shell.jsx` "· Financials".

## Functional requirements

### Shell becomes multi-section (no change to Financials)
- REQ-769 [always] The Powerful area shall show a section switcher with "Financials" and "Customers", each in its own section colour. Only sections that are built appear. (interpreted)
- REQ-770 [always] Financials shall behave exactly as accepted in A1:
  - the same URLs (`/reports/powerful/FIN-n`);
  - the same API answers for the same data;
  - the same PDF/Excel content;
  - saved views keep working.
- REQ-771 [always] A user shall see a CUS report only if they hold the permission of the classic report it replaces. (interpreted)
  - CUS-1…4 need `reports.outstanding.view`.
  - CUS-5 needs `reports.cancellations_refunds.view`. Its Waivers tab also needs `reports.waiver_register.view`.
- REQ-772 [unwanted] If a user without that permission calls a CUS report, its drill or its export, then the system shall answer 403 and the tab shall not be shown.

### Shared Customers rules
- REQ-773 [always] Every customer list shall put Regular customers first and then Family customers in their own block with their own totals. This applies on screen, in the PDF and in Excel.
- REQ-774 [always] Every CUS money figure shall come from the same per-share ledger and definitions as FIN-1:
  - Balance due = Σ positive dues per share;
  - Advance held is shown separately;
  - Net position = Balance due − Advance held.
  - The all-customers totals shall equal FIN-1 for the same filters.
- REQ-775 [always] The crown band of every CUS report shall show the section name "Customers" in Sapphire & silver. Each project's and tower's jewel is the same one as in Financials.
- REQ-776 [always] A customer row shall open Customer 360 (`/customers/:id`). A booking, bill or receipt row shall open the booking (`/bookings/:id`, on the right tab).
- REQ-777 [always] CUS screens, JSON, PDF and Excel shall never show a full PAN or Aadhaar number. KYC appears only as ✓ / ✗ and a status. (interpreted, privacy)

### CUS-1 Customer 360 Statement Book ("Everything about one customer, or all of them, one page each")
- REQ-778 [always] CUS-1 shall have the tabs Overview · Statement book · Customers · Directory · Insights.
- REQ-779 [always] CUS-1 cubes shall be:
  - Customers;
  - Active bookings;
  - Total due;
  - Advance holders (count and ₹);
  - Family customers.
- REQ-780 [always] Each customer card in the Statement book shall show:
  - the three totals: Total deal, Agreement value (Account + GST) and P5 mode;
  - received vs due per share (P5 / Account);
  - a payment-plan progress bar (% of the plan billed and % received);
  - agreement status;
  - KYC status;
  - a bills-and-receipts timeline.
- REQ-781 [always] A customer's figures in CUS-1 shall equal, to the paisa:
  - that customer's Customer 360 page;
  - the classic customer-statement;
  - the customer statement PDF.
- REQ-782 [always] The Directory tab shall list:
  - name;
  - phone (tap to call);
  - email;
  - co-applicants;
  - city;
  - source;
  - sales person;
  - KYC status;
  - bookings.
- REQ-783 [event] When the user exports CUS-1 to PDF, the system shall produce a Statement Book:
  - a cover and contents;
  - then one statement section per customer, each starting on a new page;
  - Regular first, then Family;
  - page x of y and the filters on every page.
- REQ-784 [unwanted] If the Statement Book would exceed 150 customers, then the export shall run in the background, show "Preparing N statements…" with progress, and offer the download when ready. It shall never time out. (interpreted)

### CUS-2 Payment Behaviour Scorecard ("Who pays on time and who doesn't?")
- REQ-785 [always] CUS-2 shall have the tabs Overview · Score bands · Top & bottom 10 · Customers · Trend.
- REQ-786 [always] CUS-2 shall use the classic payment-behaviour definition of "on time": a bill is on time when it is fully settled by its due date, oldest first, with receipts and approved waivers counted.
- REQ-787 [always] Each customer shall get one score from their on-time % (interpreted). The score ties to the classic bands (A = Prompt, B/C = Mostly on time, D/E = Often late):
  - A ≥ 90 %;
  - B 75–89 %;
  - C 60–74 %;
  - D 40–59 %;
  - E < 40 %;
  - "Nothing due yet" when no bill is due.
- REQ-788 [always] CUS-2 cubes shall be:
  - counts per score A–E;
  - On-time %;
  - Average days late;
  - Bounced cheques;
  - Broken promises.
- REQ-789 [unwanted] If promise dates are not recorded, then the Broken-promises cube shall read "Promise dates are not recorded yet" instead of a number.
- REQ-790 [always] The Customers tab rows shall show:
  - on-time %;
  - average days late;
  - bills due;
  - bills paid late;
  - bounces;
  - waivers;
  - reminders sent;
  - last payment date;
  - score.
- REQ-791 [always] The Trend tab shall show the on-time % for each of the last 6 months, using only data dated in that month.

### CUS-3 Today's Collection Call List ("Whom do we call today, and about what?")
- REQ-792 [always] CUS-3 shall have the tabs Call now · This week · Watch · Promises · All.
- REQ-793 [always] Each live booking with an open due shall sit in exactly one band (interpreted):
  - **Call now**: any amount past its due date;
  - **This week**: nothing overdue, but something falls due within 7 days;
  - **Watch**: the next due falls in 8–30 days.
- REQ-794 [always] Within a band, cards shall be ranked by overdue ₹ (highest first), then by the age of the oldest overdue bill.
- REQ-795 [always] Each card shall show:
  - customer;
  - flat;
  - overdue ₹ and due ₹;
  - age of the oldest bill;
  - what the call is about (stage or bill name);
  - promise note;
  - last contact;
  - next follow-up;
  - sales person;
  - phone as a tap-to-call link.
- REQ-796 [unwanted] If a customer has no follow-up history, then the card shall read "No contact recorded".
- REQ-797 [always] CUS-3 cubes shall be:
  - Call now (count and ₹);
  - This week;
  - Watch;
  - Promises noted;
  - Missed promises.
  - Missed promises reads "Promise dates are not recorded yet" (REQ-789 rule).
- REQ-798 [always] The CUS-3 Call-now overdue ₹ shall equal FIN-3 Overdue for the same filters and the same P5 visibility.

### CUS-4 KYC & Documents Readiness ("Whose papers are complete, and what is missing?")
- REQ-799 [always] CUS-4 shall have the tabs Overview · By project · Missing items · Customers × documents.
- REQ-800 [always] A booking's checklist shall be (interpreted):
  - KYC verified;
  - PAN file and Aadhaar file for every applicant;
  - every active Masters document type that applies to a customer or booking;
  - the agreement paper, once the agreement is signed.
  - Complete % = items present ÷ items required.
- REQ-801 [always] CUS-4 cubes shall be:
  - Complete %;
  - Missing KYC;
  - Missing documents;
  - Average days pending (days since the booking date for incomplete bookings).
- REQ-802 [always] The Customers × documents tab shall show one row per booking and one ✓ / ✗ column per checklist item, plus days pending.
- REQ-803 [unwanted] If Masters has no document type for an item named in the plan (e.g. photo), then CUS-4 shall not invent that column. Definitions shall say "Add a document type in Masters to track it."

### CUS-5 Cancellations, Transfers, Refunds & Waivers ("What did we lose, move or give away, and what do we still owe back?")
- REQ-804 [always] CUS-5 shall have the tabs Overview · Cancellations · Refunds · Transfers · Waivers.
- REQ-805 [always] CUS-5 cubes shall be:
  - Cancellations;
  - Refunds owed;
  - Refunds paid;
  - Forfeited;
  - Flat transfers;
  - Waivers ₹.
- REQ-806 [always] Cancellation rows shall show:
  - booking;
  - date;
  - reason;
  - deal;
  - received;
  - forfeited;
  - refund owed;
  - refund paid;
  - "Cancelled by".
- REQ-807 [always] Refund rows shall show "Approved by" from the refund record.
- REQ-808 [always] Transfer rows shall be labelled "Flat transfer (same customer)" and show the date, from flat → to flat, the reason and "By".
- REQ-809 [always] Waiver rows shall show:
  - waiver no.;
  - credit note no.;
  - booking;
  - amount;
  - reason;
  - status;
  - requested by;
  - approved by.
- REQ-810 [always] CUS-5 totals shall equal the classic cancelled-customers report and the waiver register for the same filters.
- REQ-811 [unwanted] If a cancellation or refund amount cannot be split by share from recorded data, then a user without P5 permission shall not see that amount column. No P5 word or hint shall appear in its place. (interpreted)

### Exports and speed
- REQ-812 [event] When a user exports any CUS report, the system shall produce the Royal PDF and the Excel defined in A1 REQ-765/766:
  - in the Sapphire section colour;
  - with page x of y;
  - with the filters;
  - with the user's P5 visibility respected.
- REQ-813 [always] CUS reports shall be served from data-stamped read models. Any receipt, bill, waiver, refund, cancellation, transfer, KYC or document change shall refresh the affected rows at once.
- REQ-814 [unwanted] If a CUS build fails for one report, then the other Powerful reports shall keep working and the failing tab shall say "This report could not load — try again".

## Quality requirements
```
Q-134  Tag: Speed.ReportScreen
       Scale: p95 ms, API and first full tab render, CUS-1…5 (1 user, kkt_volume ~1,500 bookings)
       Meter: lab phone profile (Fast 4G, 4× CPU) + API timing, 30 trials per tab
       Must: ≤ 1500 screen / ≤ 300 API
       Plan: ≤ 800 screen / ≤ 150 API
Q-135  Tag: Speed.UnderLoad
       Scale: pooled p95 change on existing screens (Home, booking, Customer 360, lists) with FIN-1…5 + CUS-1…5 in the mix at 10 and 25 users, vs the A1 baseline
       Meter: load lab, 300 s alternating before/after steps, ≥ 150 samples per screen per arm, 1 worker
       Must: no screen worse than +10 %
       Plan: no change
Q-136  Tag: Speed.Export
       Scale: seconds to the CUS-1 Statement Book PDF for all customers (volume DB); single-customer statement; other CUS PDF/Excel
       Meter: lab, 5 trials
       Must: ≤ 90 book / ≤ 3 single / ≤ 5 others (estimate)
       Plan: ≤ 30 book / ≤ 1 single / ≤ 3 others
Q-137  Tag: Money.TieOut
       Scale: paisa differences between CUS figures and FIN-1 / FIN-3 / Customer 360 / classic statements over the tie-out matrix (project × tower × share × customer type)
       Meter: automated tie-out
       Must: 0
       Plan: 0
Q-138  Tag: Privacy.P5
       Scale: P5 values, counts or labels in any CUS screen response, PDF text or Excel cell for a user without P5 permission
       Meter: the A1 leak scan extended to CUS-1…5
       Must: 0
       Plan: 0
Q-139  Tag: Privacy.KYC
       Scale: full PAN / Aadhaar numbers in any CUS response, PDF or Excel
       Meter: regex scan (PAN [A-Z]{5}[0-9]{4}[A-Z], 12-digit Aadhaar) on every output
       Must: 0
       Plan: 0
Q-140  Tag: Regression.Financials
       Scale: differences in FIN-1…5 JSON + PDF text + Excel cells before vs after A2 for the same data
       Meter: golden capture at the A1-final tag vs the A2 tag
       Must: 0
       Plan: 0
Q-141  Tag: Device.Phone
       Scale: CUS screens at 390 px with sideways scroll or clipped figures, over all tabs
       Meter: browser
       Must: 0
       Plan: 0
```
