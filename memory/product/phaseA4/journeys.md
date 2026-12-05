# Phase A4: Journeys (acceptance criteria)

The golden-rule proof carries over from A3. In addition, the INV golden has 0 differences.

- **JRN-464 PRJ-1 snapshot**
  - steps: Open Powerful → Projects → PRJ-1 for one project.
  - expected:
    - Amethyst & rose-gold crown, tabs and cubes.
    - Five action facts, each with a number that drills to its rows.
    - ₹ sold, Collected % and Due equal FIN-1 and the classic project-statement.
- **JRN-465 PRJ-2 nothing unbilled**
  - steps: Open PRJ-2, then complete a stage on a tscheck tower whose bookings have an instalment on it, and reopen.
  - expected:
    - Dual bars per tower.
    - Unbilled completed reads 0 when the engine billed everything.
    - After the completion, the new demands appear in Billed at once.
    - The unbilled list always equals the dues engine's own state.
- **JRN-466 PRJ-3 next demands**
  - steps: Open PRJ-3 → Timeline and Months.
  - expected:
    - Each tower shows its next stage and the ₹ to bill, split Account / P5 by the 3O rule, matching the engine preview.
    - Undated stages sit in "Not yet scheduled".
    - Totals equal plan-position and FIN-5 for those stages.
- **JRN-467 PRJ-4 comparison**
  - steps: Open PRJ-4 → Ranking.
  - expected:
    - Towers and projects side by side on the six measures, with ahead / behind chips.
    - Each figure equals its source report.
- **JRN-468 PRJ-5 delays**
  - steps:
    1. Set a planned date in the past on a pending tscheck stage.
    2. Re-plan it once.
    3. Open PRJ-5.
  - expected:
    - The stage shows "Running late N days" and "Re-planned 1 time", against the first planned date as baseline.
    - ₹ waiting equals the engine preview for that stage.
    - Stages with no planned date read "Not yet scheduled".
- **JRN-469 Account figures only**
  - steps: Open PRJ-1…5 and their exports as accounts.ao.
  - expected:
    - Account ₹ only.
    - Average rate is hidden.
    - The leak scan finds 0 P5 words or values in JSON, PDF and Excel.
- **JRN-470 Permissions and cards**
  - steps:
    1. As a user without `reports.construction_vs_plan.view`, open Projects.
    2. Then open the hub as Owner.
  - expected:
    - For that user, PRJ-2 and PRJ-5 are hidden, and their API, drill and export return 403.
    - As Owner, the hub has a Projects group of bookmark cards with photos.
    - PRJ-1 shows Sold % and PRJ-2 shows Unbilled ₹ (or "All billed ✓").
- **JRN-471 Phone and exports**
  - steps: At 390 px open every PRJ tab, then export each report to PDF and Excel.
  - expected:
    - No sideways scroll; a Filters bottom sheet; card rows.
    - The Royal PDF has page x of y and the filters.
    - The Excel has a Data sheet, and its figures equal the screen.
