# Phase A2: Journeys (acceptance criteria)

Every journey also carries the golden-rule proof:
- **Financials:** FIN-1…5 are identical before and after A2 (Q-140).
- **Truth harness:** 0 differences on the classic reports and Universal.
- **Other gates:**
  - tie-out 0;
  - oldmodel 8/8;
  - Q-96 identical;
  - both suite modes give 0 new failures;
  - CI clean;
  - served == fresh.
- **A1 journeys:** JRN-408…421 stay valid and none is superseded.

- **JRN-422 Open Customers**
  - steps:
    1. Sign in as Owner.
    2. Open Reports → Powerful.
    3. Switch the section to Customers.
    4. Open CUS-1.
  - expected:
    - The section switcher shows Financials and Customers.
    - The Customers crown band is Sapphire & silver, with code, name, the question, filter chips, the as-of time and "Ties to ledger ✓".
    - The tabs are Overview · Statement book · Customers · Directory · Insights.
    - FIN-1…5 still open at their old URLs with the same figures.
    - Classic reports and Universal are unchanged.
- **JRN-423 CUS-1 ties to Financials and Customer 360**
  - steps:
    1. Read the CUS-1 totals for all projects, then for one project.
    2. Open three customers in Customer 360.
    3. Download their customer statement PDFs.
  - expected:
    - The CUS-1 Total due, Advance held and Net position equal FIN-1 for the same filters.
    - Each customer's three totals, received and due per share equal their Customer 360 page, the classic customer-statement and the statement PDF, to the paisa.
- **JRN-424 Regular first, Family after**
  - steps: Open CUS-1 Statement book, CUS-2 Customers and CUS-3 All. Export CUS-1 to PDF and Excel.
  - expected:
    - Regular customers come first.
    - Family customers follow in their own block, with their own totals.
    - The same order appears in the PDF and Excel.
    - Filter Customer type = Family shows only the Family block.
- **JRN-425 Statement Book PDF**
  - steps:
    1. Export CUS-1 to PDF for one tower.
    2. Then export it for all projects.
  - expected:
    - The one-tower book has a cover, contents, then one statement per customer, each starting on a new page.
    - Every page shows "Page x of y" and the active filters.
    - The all-projects book (more than 150 customers) runs in the background with "Preparing N statements…" and progress, then downloads.
    - It never times out.
    - Its figures equal the screen.
- **JRN-426 Directory**
  - steps: Open CUS-1 → Directory on a phone (390 px) and tap a phone number.
  - expected:
    - Each row shows name, phone, email, co-applicants, city, source, sales person, KYC status and bookings.
    - The phone opens a tel: link.
    - No full PAN or Aadhaar number appears anywhere.
    - There is no sideways scroll.
- **JRN-427 CUS-2 scores** (interpreted)
  - steps:
    1. Open CUS-2 → Score bands.
    2. Tap band A, then band E.
    3. Open the Customers tab and compare it with the classic payment-behaviour report.
  - expected:
    - Every customer with a due bill has exactly one score:
      - A ≥ 90 %;
      - B 75–89 %;
      - C 60–74 %;
      - D 40–59 %;
      - E < 40 %.
    - The others show "Nothing due yet".
    - Each customer's on-time %, average days late, bounces and waivers equal the classic report.
    - Each band's drill lists exactly its customers.
- **JRN-428 Honest promises**
  - steps: Open CUS-2 and CUS-3 on data where no promise dates exist.
  - expected:
    - The Broken-promises and Missed-promises cubes read "Promise dates are not recorded yet".
    - No number is shown or invented.
    - The Promises tab lists the recorded promise notes.
- **JRN-429 CUS-3 call bands** (interpreted)
  - steps:
    1. Open CUS-3 → Call now, then This week and Watch.
    2. Tap a phone number.
  - expected:
    - Every live booking with an open due appears in exactly one band:
      - Call now: something overdue;
      - This week: due within 7 days;
      - Watch: due in 8–30 days.
    - Cards are ranked by overdue ₹ (highest first).
    - Each card shows flat, overdue/due ₹, oldest-bill age, what the call is about, promise note, last contact (or "No contact recorded"), next follow-up, sales person and a tel: link.
    - The Call-now overdue ₹ equals FIN-3 Overdue.
- **JRN-430 CUS-4 readiness** (interpreted)
  - steps:
    1. Open CUS-4 → Customers × documents.
    2. Upload a missing PAN file for one applicant.
    3. Reopen the report.
  - expected:
    - Each booking's row shows ✓ / ✗ for KYC verified, PAN and Aadhaar per applicant, each active Masters document type, and the agreement paper once signed.
    - Complete % = present ÷ required.
    - After the upload, that row turns ✓ at once and Complete % rises.
    - Without a Masters "photo" type, there is no photo column, and Definitions say how to add one.
- **JRN-431 CUS-5 cancellations, refunds, transfers, waivers**
  - steps:
    1. Open each CUS-5 tab.
    2. Compare it with the classic cancelled-customers report and the waiver register.
  - expected:
    - Cancellation rows show date, reason, deal, received, forfeited, refund owed/paid and "Cancelled by".
    - Refund rows show "Approved by".
    - Transfers read "Flat transfer (same customer)", showing from → to flat.
    - Waiver rows show the waiver no., credit note no., requested by and approved by.
    - All totals equal the classic reports to the paisa.
- **JRN-432 Account figures only**
  - steps:
    1. Sign in as a user with outstanding and cancellations permissions but without P5.
    2. Open CUS-1…5 and their drills.
    3. Export each to PDF and Excel.
  - expected:
    - Only Account figures appear, with the "Account figures" badge.
    - The leak scan finds 0 P5 amounts, counts, columns or labels in JSON, PDF text and Excel cells.
    - A customer who owes only P5 does not appear in CUS-3.
    - No amount column that cannot be split by share is shown.
- **JRN-433 Permission gate**
  - steps:
    1. Sign in as a user without `reports.cancellations_refunds.view`.
    2. Open the Customers section, then call the CUS-5 API, its drill and its export directly.
  - expected:
    - The CUS-5 tab is not shown.
    - All three calls return 403.
    - CUS-1…4 still work for them if they hold `reports.outstanding.view`.
- **JRN-434 Drill everywhere**
  - steps: Tap a cube, a bar segment and a row on each CUS report.
  - expected:
    - Each opens the rows behind the number, and the counts and ₹ add up to it.
    - A customer row opens `/customers/:id`.
    - A booking, bill or receipt row opens `/bookings/:id` on the right tab.
- **JRN-435 Multi-select filters and saved views**
  - steps:
    1. In CUS-3 choose 2 towers, BHK 2 and 3, Regular only and one sales person.
    2. Save the view as "Tower calls".
    3. Reopen the view, then reopen FIN-1 and one of its old saved views.
  - expected:
    - Every cube, card and row reflects exactly the filter set.
    - The saved view restores all filters and the tab.
    - The old Financials saved views still restore correctly.
- **JRN-436 Phone**
  - steps: At 390 px open every tab of CUS-1…5 and the Filters sheet.
  - expected:
    - One "Filters · N active" button opens the bottom sheet.
    - Card rows show 3 key figures and an expand control.
    - Segment cards wear their jewels.
    - No tab has sideways scroll or clipped figures.
- **JRN-437 A write refreshes Customers**
  - steps:
    1. Record a ₹1,000 receipt on a booking.
    2. Then reopen CUS-1, CUS-2 and CUS-3.
  - expected:
    - All three show the receipt at once, and no figure is stale.
    - Only the affected rows are recomputed.
    - Masters and unrelated caches are not invalidated.
- **JRN-438 Royal exports for every CUS report**
  - steps: Export CUS-2, CUS-3, CUS-4 and CUS-5 to PDF and Excel and open the files.
  - expected:
    - The PDF has a cover, contents, cubes, charts, tables, insights and definitions, in Sapphire with jewels and ₹.
    - Every page carries "Page x of y" and the filters.
    - The Excel has a crown band, a sheet per table plus Data, frozen headers, totals and ₹ formats.
    - Both show the same figures as the screen.
    - A repeat export is instant.
- **JRN-439 Speed and nothing old changed**
  - steps:
    1. Run the lab with FIN-1…5 and CUS-1…5 in the mix at 10 and 25 users (pooled, ≥ 150 samples per screen per arm).
    2. Run all the gates and the Financials golden capture.
  - expected:
    - The CUS API p95 is within Q-134.
    - No existing screen is worse than +10 % (Q-135).
    - FIN-1…5 are identical (Q-140).
    - The classic reports and Universal give byte-identical figures.
