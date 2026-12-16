# Phase A5: Journeys (acceptance criteria)

The golden-rule proof carries over. In addition, the INV and PRJ goldens have 0 differences.

- **JRN-472 ENQ-1 funnel**
  - steps: Open Powerful → Inquiries → ENQ-1 for this month, then compare it with last month.
  - expected:
    - Topaz & champagne crown, a funnel with % per step, and Lost aside.
    - Counts equal the classic lead-funnel for the same filters.
    - The period compare shows both periods.
- **JRN-473 ENQ-2 sources**
  - steps: Open ENQ-2 → Sources.
  - expected:
    - Per source: inquiries → visits → bookings → ₹ booked, equal to the classic source-performance.
    - The best source is the one with the most bookings.
- **JRN-474 ENQ-3 discipline**
  - steps:
    1. On a tscheck lead, log a follow-up after its promised date.
    2. On another, log one before its promised date.
    3. Open ENQ-3.
  - expected:
    - The first counts as late and the second as on time.
    - Due today, Overdue and the response bands equal the classic follow-ups and response-time reports.
- **JRN-475 ENQ-4 visits**
  - steps: Open ENQ-4 → Weekly and Register.
  - expected:
    - Weekly bars with a conversion line.
    - Visit → booking %, No-show and Repeat visits equal the classic visit-conversion and register.
- **JRN-476 ENQ-5 pipeline**
  - steps: Open ENQ-5 → Pipeline, Ageing, Lost, then the Lead register.
  - expected:
    - Stage stacks per person.
    - Pipeline value is labelled as stated budgets.
    - The ageing bands and lost reasons equal the classic reports.
    - The register lists every lead, and its rows open the lead.
- **JRN-477 Freshness**
  - steps: Create a tscheck lead and move it to Contacted, then reopen ENQ-1 and ENQ-3.
  - expected:
    - It counts at once in Inquiries and Contacted.
    - Its first-reply time appears in the response band.
- **JRN-478 Permissions and cards**
  - steps:
    1. As a user without `reports.site_visit_conversion.view`, open Inquiries.
    2. Then open the hub as Owner.
  - expected:
    - For that user, ENQ-4 is hidden, and its API, drill and export return 403.
    - As Owner, the hub has an Inquiries group of bookmark cards with photos and the two live headlines.
- **JRN-479 Phone and exports**
  - steps: At 390 px open every ENQ tab, then export each report.
  - expected:
    - No sideways scroll and card rows.
    - The Royal PDF has page x of y and the filters.
    - The Excel has a Data sheet, and its figures equal the screen.
