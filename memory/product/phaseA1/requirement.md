# Phase A1: Powerful Reports · Financials (FIN-1 … FIN-5)

Version: phase-a1

## Goal
The owner opens Reports → Powerful → Financials and gets five royal, tabbed, jewel-themed reports, built exactly like the approved gallery v3 (`/review/reports-plan/v3.html`). Every figure ties to the ledger, every number drills to its booking, every filter is multi-select, and the PDF and Excel are as beautiful as Universal. Nothing that exists today changes.

## Owner words
- 2026-11-27: "Approved, build the whole Financials section now."
- "Staff who are not allowed to see P5 → Account figures only."
- Universal stays untouched; its look is discussed after Financials.
- Golden rules (`golden_rules.md`): build on the original, break nothing, nothing affects live except through Republish, small phases, design for 10,000 users, claim capacity only with tests.

## Sources
- `reports_plan_v3.md` §2–3, the anatomy and FIN-1…5 tables.
- Gallery v3: tabs, segment cards, filter sheet, before → after.
- `jewel_themes.md`: the 12 jewels, the contrast table and the mapping rule.

## Functional requirements

### Shell, shared by every Powerful report
- REQ-744 [always] Reports shall gain a "Powerful" area with section tabs (Financials first). Today's reports stay where they are under "Classic reports", and Universal is unchanged.
- REQ-745 [always] Every Powerful report shall have:
  1. the crown band in the section colour: code, name, the question, active-filter chips, the as-of time and the "Ties to ledger ✓" seal on money reports;
  2. a sticky tab bar with the Option B five-colour borders (moving colours on the active tab only);
  3. per tab: KPI cubes with ▲▼ against the compare period, a hero visual, 2 supporting visuals, "What this tells you", a detail view and definitions.
- REQ-746 [always] Filters shall be multi-select and the same on every report:
  - Project, Tower, Flat type, Floor band, Facing, Customer type (Regular/Family), Sales person, Booking status;
  - Date preset (Today / This week / This month / Quarter / FY / Custom) and Compare (previous period / same period last year);
  - Money share (P5 / Account / Both) and Scale (exact / ₹ L / ₹ Cr);
  - plus each report's own extras.
  - The options come from real data, never placeholders.
- REQ-747 [always] On a phone, the filters shall open from one "Filters · N active" button as a bottom sheet with a single row of active chips. On desktop they shall sit in one compact row plus "More filters". They shall never fill the screen.
- REQ-748 [event] When a user saves a filter set under a name, the system shall list it under "Saved views" for that user, and opening it restores every filter and the tab.
- REQ-749 [always] Projects and towers shall appear as royal segment cards:
  - the jewel crest, a collected-% ring, 3 carved figure tiles (Deal · Received · Due), and a received / due / not-billed bar;
  - P5 / Account / Home-loan chips;
  - "More" for the remaining measures in a 2-column grid;
  - a swipe carousel per project on a phone, a grid on desktop;
  - a "Group by" control (Project / Tower / Customer / Month) where the plan lists it.
- REQ-750 [always] Detail tables shall be royal tables on desktop (sticky header and first column, totals band) and card rows on a phone (3 key figures plus an expand), with no sideways scrolling.
- REQ-751 [always] Every figure, cube, bar segment and row shall drill to the rows behind it. Every row opens its booking, customer, bill or receipt.

### Jewel themes and meaning colours
- REQ-752 [always] Every project and every tower shall wear its own jewel from the 12-jewel set, following `jewel_themes.md`:
  - no two towers on one screen share a jewel;
  - a tower's jewel never equals its project's.
- REQ-753 [always] Once a project or tower has a jewel, it shall keep it in every report, tab, PDF and Excel. Adding a new project or tower shall never change an existing one's jewel. (interpreted: the assignment is stored the first time it is needed and never reassigned)
- REQ-754 [always] Meaning colours shall never change with the jewel: Received green ✓, Due crimson ⚑, Not billed grey ○, the fixed P5 / Account / Home-loan chip colours, and ▲ green / ▼ red. Every text-on-colour pair shall be ≥ 4.5:1.

### Money truth and P5 visibility
- REQ-755 [always] Every money figure shall come from the same ledger and definitions as today's statements. Received shall be shown as "Received (flat value)" + "Other charges received" = "Total received", so it can be compared with any classic report.
- REQ-756 [always] A user without P5 permission shall see **Account figures only**. Every total, cube, chart, row, insight, PDF and Excel is computed on Account alone, with no P5 amount, count, column or hint. A small "Account figures" badge sits in the crown band. (owner: "Account figures only")
- REQ-757 [unwanted] If a report would need a figure that has no data, then it shall say so plainly (e.g. "Promise dates are not recorded yet", "Stages without a planned date"). It shall never invent or spread values.

### FIN-1 Money Position ("Where is all our money right now?")
- REQ-758 [always] FIN-1 shall have the tabs Overview · By project & tower · P5 vs Account · Table · Insights.
  - Cubes: Total deal, Bills raised, Total received (P5/Account), Balance due, Not yet billed, Advance held, Refunds owed.
  - Hero: the waterfall Total deal → Not yet billed → Billed → Received → Due.
  - It ties to the ledger and to today's project-statement totals to the paisa.
- REQ-759 [optional] Where an As-of date is chosen, FIN-1 shall show the position as it stood at the end of that day, from dated ledger entries.

### FIN-2 Collections ("How much came in, when, how, into which bank?")
- REQ-760 [always] FIN-2 shall have the tabs Overview · Day book · Bank-wise · Cheques · Modes.
  - Cubes: Collected, vs last period, Receipts, Average receipt, Cheques in hand, Home-loan money.
  - Hero: stacked bars by day, week or month, split by mode.
  - Extra filters: Mode ☑, Bank ☑, Cleared / in hand / bounced ☑, Received by ☑.
  - The Day book lists every receipt per date, with daily totals that equal the period total.
- REQ-761 [always] "Collected" shall use the bank-clearing basis of today's definitions. Cheques in hand and bounced cheques sit on their own lines and are never counted as collected.

### FIN-3 Dues & Ageing ("Who owes what, and for how long?")
- REQ-762 [always] FIN-3 shall have the tabs Overview · Ageing bands · Top debtors · Customers · Trend.
  - Bands: 0–30, 31–60, 61–90 and 90+ days past due date, plus an "Other bills" part for lines without a due date.
  - Total due equals FIN-1 Balance due.
  - Rows show oldest bill and its age, last payment, next due, phone (tap to call) and agreement status.

### FIN-4 GST Register ("What GST did we bill and collect?")
- REQ-763 [always] FIN-4 shall be Account-only for every user and have the tabs Overview · Invoices · Rates · Series check.
  - Columns: taxable value, CGST, SGST (IGST if present), total.
  - Rate split: 1 %, 5 % and 18 %, month-wise.
  - The Series check lists every gap or skipped number with its recorded reason.
  - Totals equal Σ invoice GST.

### FIN-5 Cash-flow Forecast ("What should come in over the next 12 months?")
- REQ-764 [always] FIN-5 shall have the tabs Overview · By month · By project · Stages.
  - Billed-unpaid amounts are placed by their due dates.
  - Not-yet-billed stage amounts are placed by the stage plan's planned date where one exists. Otherwise they go into a clearly labelled "Not yet scheduled — no planned date" bucket.
  - Billed-unpaid equals FIN-1 Balance due, and Expected equals FIN-1 Not yet billed.

### Exports
- REQ-765 [event] When a user exports a Powerful report, the system shall produce a **Royal PDF** from the real PDF engine, with:
  - a cover;
  - contents;
  - cubes, charts, tables, insights and definitions;
  - jewel themes and meaning colours;
  - ₹ in the right font;
  - page x of y, the report code, the as-of time and the active filters;
  - the user's P5 visibility respected.
- REQ-766 [event] When a user exports to Excel, the system shall produce a workbook with:
  - a crown header band;
  - one sheet per table plus a "Data" sheet of raw rows;
  - frozen headers, totals and ₹ formats;
  - the same figures as the screen and the user's P5 visibility respected.

### Speed and safety
- REQ-767 [always] Powerful reports shall be served from data-stamped read models, so that repeat views and repeat exports of unchanged data are instant, and any money write refreshes them at once.
- REQ-768 [always] Nothing existing shall change:
  - classic reports, Universal and their figures (truth harness 0 differences);
  - tie-out 0, oldmodel 8/8, Q-96 identical, both suite modes 0 new failures, CI build clean, served == fresh;
  - nothing runs at startup that writes business data.

## Quality requirements
```
Q-127  Tag: Speed.ReportScreen
       Scale: p95 ms to first full tab render for FIN-1…5 (1 user, kkt_volume ~1,500 bookings)
       Meter: lab phone profile (Fast 4G, 4× CPU) + API timing
       Must: ≤ 1500 screen / ≤ 300 API
       Plan: ≤ 800 screen / ≤ 150 API
Q-128  Tag: Speed.UnderLoad
       Scale: p95 change on existing screens (Home, booking, lists) when the lab mix includes FIN-1…5 at 10 and 25 users
       Meter: load lab before/after, 1 worker
       Must: no screen worse than +10 %
       Plan: no change
Q-129  Tag: Speed.Export
       Scale: seconds to a FIN-1 Royal PDF / Excel (volume DB); repeat of the same data
       Meter: lab
       Must: ≤ 5 / ≤ 1 repeat
       Plan: ≤ 3 / instant
Q-130  Tag: Money.TieOut
       Scale: paisa differences between FIN figures and the ledger / classic statements over every filter combination in the tie-out matrix
       Meter: automated tie-out (project × tower × share × period)
       Must: 0
       Plan: 0
Q-131  Tag: Privacy.P5
       Scale: P5 values, counts or labels in any screen response, PDF text or Excel cell for a user without P5 permission
       Meter: leak scan on API JSON + extracted PDF text + Excel cells
       Must: 0
       Plan: 0
Q-132  Tag: Device.Phone
       Scale: screens at 390 px with horizontal scroll or clipped figures, over all tabs of FIN-1…5
       Meter: browser
       Must: 0
       Plan: 0
Q-133  Tag: Look.Contrast
       Scale: text-on-colour pairs below 4.5:1 across the 12 jewels + meaning colours
       Meter: contrast script
       Must: 0
       Plan: 0
```
