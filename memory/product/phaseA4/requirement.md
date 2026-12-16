# Phase A4: Powerful Reports · Projects (PRJ-1 … PRJ-5)

Version: phase-a4

## Goal
Five royal Projects reports in **Amethyst & rose-gold**, on the same Powerful shell. Each answers one project question in one look:
- how the project is doing;
- whether every completed stage has been billed;
- what the next stages will bill;
- which tower is ahead;
- which stages are late, and what that delay is costing in collections.

All money comes from the existing ledger and dues engine. Nothing new is invented, and nothing old changes.

## Owner words
- 2026-11-29 night: "Build at least 20 reports … Do not rush. Plan deeply … small and perfect pockets … be very, very sensitive to what we have already built."
- The plan he approved: `reports_plan_v3.md` §3 PROJECTS.

## Facts found in the code (2026-11-29)
- **Stages per tower:** embedded in `blocks.construction_stages[]`, with:
  - `stage_id`, `seq`, `name`, `is_possession`;
  - `status` (Pending / In Progress / Completed);
  - `started_on`, `completed_on`, `completed_at`;
  - optional `planned_date`.
  - The stage order comes from `stage_sequence_for_block`.
  - `construction_percent` = completed ÷ total, with equal weight. There is no per-stage weight.
- **Billing:**
  - Completing a stage raises demands through `dues_engine.raise_demands_batch`.
  - Stage bills are `db.demands` rows with `trigger_type` ON_STAGE/ON_POSSESSION and `trigger_stage_id`.
  - `dues_engine.schedule()` / `_raised_state` already know each instalment's state: billed, not yet due, reached-and-billed-with-next, or migrated_pending (reached but never billed).
- **Planned-date history:** only the current `planned_date` is stored. Every change is audited (`construction.planned_date`, before/after).
- **Classic reports merged:**
  - `project-statement` (`reports.project_statement.view`);
  - `construction-vs-plan` (`reports.construction_vs_plan.view`; per tower stage: status, completed_on, planned_on, demanded / collected / balance, expected for pending stages);
  - `stage-bills` and `plan-position` (`reports.outstanding.view`).

## Functional requirements
- REQ-856 [always] **PRJ-1 Project Snapshot.**
  - Tabs: Overview · Towers · Actions · Trend · Insights.
  - Cubes:
    - Sold % (units);
    - ₹ sold;
    - Collected %;
    - Due;
    - Construction %;
    - Next stage;
    - Agreement pending.
  - The hero is a one-page snapshot with the **top 5 action facts**. Each fact is a sentence with a number and a drill, for example:
    - "2 completed stages not billed";
    - "₹X overdue more than 90 days";
    - "3 holds expire this week";
    - "5 agreements pending beyond 10 %";
    - "1 stage 30 days late".
  - Supporting: a sold / unsold donut and a 6-month collection trend.
  - Money figures equal FIN-1 and the classic project-statement for the same filters.
- REQ-857 [always] **PRJ-2 Construction vs Billing.**
  - Tabs: Overview · Towers · Unbilled · Stages · Insights.
  - Cubes: Stages done · Billed ₹ · Unbilled completed (count, which must be 0) · ₹ unbilled.
  - The hero shows dual progress bars per tower: construction % vs billed %.
- REQ-858 [always] "Unbilled completed" shall be computed only through the dues engine's own instalment state, never a parallel rule.
  - It counts a stage that is Completed for a tower while a live booking has an instalment on that stage with no live (non-voided) demand.
  - It excludes instalments the engine treats as absorbed, or as reached and billed with the next stage.
  - Every unbilled row names the booking, the stage and the expected ₹.
- REQ-859 [always] **PRJ-3 Next Demands Forecast.**
  - Tabs: Overview · Towers · Timeline · Months · Table.
  - Cubes: Next stage per tower · ₹ to bill on the next stage · Account / P5 split · Agreement-pending count.
  - The hero is a stage timeline per tower with ₹ bubbles.
  - Supporting: stacked ₹ by month of planned date. Stages without a planned date sit in "Not yet scheduled — no planned date" and are never given an invented date.
  - The expected ₹ and its split shall use the dues engine's own preview of the 3O billing rule (P5 first, Account overflow and the 10 % cap), never a re-implementation.
  - Figures equal the classic plan-position and FIN-5 for the same stages.
- REQ-860 [always] **PRJ-4 Tower & Project Comparison** (new).
  - Tabs: Overview · Measures · Ranking · Table · Insights.
  - Measures, side by side per tower and per project: Sold % · ₹ sold · Average rate · Collected % · Due · Construction %.
  - A ranking table with "ahead" / "behind" chips against the project average.
- REQ-861 [always] **PRJ-5 Milestones & Delays** (new).
  - Tabs: Overview · Timeline · Delayed · Re-planned · Table.
  - For a completed stage, delay = `completed_on` − `planned_date`.
  - For a pending stage past its planned date, delay = today − `planned_date` ("running late").
  - The baseline is the first planned date recorded in the audit log (`construction.planned_date`) if one exists, else the current one. A stage shows "Re-planned N times".
  - Cubes: On time · Delayed · Running late · Average delay days · ₹ waiting on delay. ₹ waiting = the expected bill ₹ of running-late stages, using the REQ-859 engine preview.
  - The hero shows planned vs actual timeline bars per tower.
  - Stages without a planned date read "Not yet scheduled".
- REQ-862 [always] Permissions (REQ-771 rule):
  - PRJ-1 and PRJ-4 need `reports.project_statement.view`;
  - PRJ-2 and PRJ-5 need `reports.construction_vs_plan.view`;
  - PRJ-3 needs `reports.outstanding.view`.
- REQ-863 [unwanted] For a user without P5 permission:
  - every ₹ shall be the Account share only, including the next-stage split showing Account only;
  - ₹ sold shows the Agreement value;
  - the deal-derived Average rate is hidden (REQ-854 rule);
  - no P5 word or hint appears.
- REQ-864 [always] All A1 shell rules (REQ-744…757, 765…768) and A2 REQ-776 apply. Rows open the tower's construction page (`/construction?block=`), the booking or the stage. Royal PDF/Excel get page x of y, filters and a Data sheet.
- REQ-865 [always] The Reports hub and the Powerful landing gain a "Projects" group of bookmark cards in Amethyst & rose-gold, with RC photos:
  - PRJ-1 aerial;
  - PRJ-2 construction;
  - PRJ-3 forecast;
  - PRJ-4 tower;
  - PRJ-5 hourglass.
  - Live headlines: PRJ-1 "Sold %" and PRJ-2 "Unbilled ₹". A 0 here is good news and shows as "All billed ✓".
- REQ-866 [event] When a stage is completed, a planned date is set, or a demand is raised or voided, the affected PRJ rows shall refresh at once.

## Quality requirements
```
Q-153  Tag: Money.TieOut.Projects
       Scale: paisa differences: PRJ vs FIN-1 / FIN-5 / project-statement / construction-vs-plan / stage-bills / plan-position, over the tie-out matrix
       Meter: automated tie-out
       Must: 0
Q-154  Tag: Truth.Unbilled
       Scale: disagreements between the PRJ-2 unbilled list and the dues engine's own instalment state, over all live bookings (volume DB)
       Meter: automated cross-check
       Must: 0
Q-155  Tag: Speed.ReportScreen
       Scale: API p95 ms, PRJ-1…5, 1 user, volume DB
       Meter: 30 trials
       Must: ≤ 300
       Plan: ≤ 150
Q-156  Tag: Privacy.P5
       Scale: P5 values, counts or labels in PRJ outputs for a no-P5 user
       Meter: leak scan
       Must: 0
```
