# Phase R1: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`. All earlier journeys stay valid.

## R1-A / R1-B Universal builder on screen
- **JRN-278** Universal tab
  - steps: Open Reports.
  - expected: First tab "Universal" with 10 tiles (Universal builder, Finance book, Inventory book, Whole-project book, Whole-company book, Customer book, Company summary, Tower complete, Payment dues list, Payment method analysis); the other tabs and their 50 reports unchanged.
- **JRN-279** Everything selected
  - steps: Open the builder; keep all filters on All; Select all; Open on screen.
  - expected: Sections render in order with Elite cards, charts and insight sentences; scope sentence, as-of, report code and "Ties to ledger ✓" visible; each section loads ≤ 300 ms server time; 0 console errors.
- **JRN-280** Filters combine
  - steps: Filter Project = Shree Ganesh Heights, Tower = A, Flat type = 2BHK, Customer type = Regular, Overdue more than 30 days.
  - expected: Scope sentence reads exactly that; every section shows only matching bookings; figures equal the same filter in Outstanding / Customer status.
- **JRN-281** Click through
  - steps: Click the Balance due card, then a customer row.
  - expected: Rows behind the figure, sum equals the card; the row opens the booking.
- **JRN-282** Compare and scale
  - steps: Set Compare with = last month; switch scale ₹ Cr → ₹ L → exact.
  - expected: Change chips and insights use last month's as-of figures; one scale across the view; exact ₹ shows full rupees.
- **JRN-283** Family on its own pages
  - steps: With Ajay Malhotra in Family, open the Customer pages and the Executive summary.
  - expected: Regular customers first, then a "Family" divider and his page; summaries show Regular / Family / All; Regular + Family = All.
- **JRN-284** Saved view
  - steps: Save the JRN-280 selection as "Tower A overdue"; reopen it.
  - expected: Same filters and sections restored.

## R1-C Book and workbook
- **JRN-285** Complete PDF book
  - steps: Select all; Download PDF book; watch progress; open the file.
  - expected: Cover, contents with correct page numbers and bookmarks, dividers, every page with company / scope / as-of / page x of y / code / verify / "Ties to ledger ✓", vector charts, wide tables landscape with repeated headers, ₹ renders, no empty page, no negative due, no "cash"; built ≤ 60 s on preview.
- **JRN-286** Same selection, same file
  - steps: Download the same selection again without new data; then post a receipt and download again.
  - expected: Second download is instant and identical; after the receipt a new build with the new figure.
- **JRN-287** Excel workbook
  - steps: Download Excel workbook for the Finance book.
  - expected: One sheet per section, frozen headers, filters on, totals, Indian format, booking links open the app; figures equal the PDF.
- **JRN-288** Build survives trouble
  - steps: Restart the backend during a build.
  - expected: Job shows "Build stopped — try again"; restart works; no partial file served.

## R1-D Books
- **JRN-289** Five books
  - steps: Open each of the five books (Finance, Inventory, Whole project for SGH, Whole company, Customer book for Tower A).
  - expected: Each opens with its preset sections; each downloads as PDF and Excel; Customer book has one customer per page, Regular then Family.

## R1-E Four reports
- **JRN-290** Company summary
  - steps: Open Company summary.
  - expected: Rows per project / tower with Regular / Family / remaining, area sold, deal value, bills raised + progress %, received by P5 / Account / Home loan, refunds owed, balance due, advance; Family box; loan disbursements with dates incl. "General"; Money from all sources = customers + family + loan disbursements; totals tie to the parts.
- **JRN-291** Tower complete
  - steps: Open Tower complete for SGH Tower A.
  - expected: KPI cards, stacking grid (family coloured), ageing strip, flat rows with every column; Family rows on their own page; no negative due (advance column instead).
- **JRN-292** Payment dues list
  - steps: Open Payment dues list.
  - expected: Project → tower → customer with phone, flat, agreement, billed, received, balance, days overdue, band, last payment, next due, P5 / Account split; subtotals; Family separate; ties to Outstanding.
- **JRN-293** Payment method analysis
  - steps: Open Payment method analysis for this financial year.
  - expected: Methods by project and month incl. cheque cleared / pending / bounced and home-loan; receipt list where every receipt shows its document number; totals tie to Collections.

## Proof
- **JRN-294** Ties and speed hold
  - steps: Run tie-out laws, equivalence and perf on preview / medium / volume; build the complete book on volume.
  - expected: 0 differences; existing figures unchanged; sections ≤ 300 ms; volume book ≤ 360 s and ≤ 1 GB with no pod restart.
