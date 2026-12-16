# Phase A5: Powerful Reports · Inquiries (ENQ-1 … ENQ-5)

Version: phase-a5

## Goal
Five royal Inquiries reports in **Topaz & champagne**:
- how inquiries turn into bookings;
- which sources bring real buyers;
- whether the team replies fast and follows up on time;
- whether visits convert;
- each person's pipeline and why leads are lost.

All figures tie to the classic lead reports.

## Owner words
- 2026-11-29 night: "Build at least 20 reports …"
- The plan he approved: `reports_plan_v3.md` §3 INQUIRIES.

## Facts found in the code (2026-11-29)
- **Lead stages:** New, Contacted, Site Visit Scheduled, Site Visit Done, Negotiation, Converted, Lost. Every change is timestamped in `stage_history[] {status, at, by, note}`.
- **First response** = the first `stage_history` entry that is not New, minus `created_at`. There is no separate first-contact field.
- **Follow-ups:** `follow_ups[] {at, note, next_follow_up_at, by}` is a log. The promised date is the previous entry's `next_follow_up_at`. There is no per-follow-up due, done or outcome field.
  - Follow-up state (Overdue / Today / Upcoming) has one definition in `services/follow_up.py`. A date-only value is due at the end of that business day.
- **Visits:** `db.site_visits`:
  - `lead_id`, `date`, `slot_start`, `status` (Confirmed / Rescheduled / Completed / No-show / Cancelled), `outcome`, `visit_number`, `assigned_to`, `timeline[]`.
  - Repeat visits = more than one visit per lead.
- **Classic definitions** (`reports_v3/leads.py`): funnel (current-status reach), sources, follow-ups, response-time bands, visits, visit-conversion, team, ageing, lost, register.
  - Permissions: `reports.lead_funnel.view`; visit reports use `reports.site_visit_conversion.view`.

## Functional requirements
- REQ-871 [always] **ENQ-1 Inquiry Funnel.**
  - Tabs: Overview · Funnel · By project · Period compare · Insights.
  - Cubes: Inquiries · Contacted % · Visit % · Booked % · Lost %.
  - The hero is a funnel New → Contacted → Visit scheduled → Visit done → Negotiation → Booked, with Lost aside and the % at each step.
  - It uses the classic reach definition, so the figures tie.
  - Supporting: this period vs the last period of the same length.
- REQ-872 [always] **ENQ-2 Source Performance.**
  - Tabs: Overview · Sources · Conversion · Table · Insights.
  - Cubes: Best source (most bookings) · Bookings per source · ₹ booked per source.
  - Bars per source: inquiries → visits → bookings → ₹.
  - ₹ booked is the agreement value, as in the classic report.
- REQ-873 [always] **ENQ-3 Follow-up Discipline & Response Time.**
  - Tabs: Overview · Response · Due & overdue · Discipline · Table.
  - Cubes: Median first reply · Due today · Overdue · Missed · On-time %.
  - Response bands are the classic ones: within 1 h, 1–4 h, 4–24 h, 1–3 days, over 3 days, not yet.
- REQ-874 [always] A logged follow-up is "on time" when its `at` is no later than the previous entry's promised `next_follow_up_at`, using the follow_up service's end-of-business-day rule for date-only values. Otherwise it is "late". (interpreted)
  - "Missed" = open leads whose current follow-up is Overdue (classic state).
  - Bars per sales person show on time vs late.
- REQ-875 [always] **ENQ-4 Site Visits & Conversion.**
  - Tabs: Overview · Weekly · By project & person · Register · Insights.
  - Cubes: Visits · Completed · No-show · Visit → booking % · Repeat visits.
  - Weekly bars of visits with a conversion line.
  - Visit → booking % = classic visit-conversion (Completed visits whose lead converted ÷ Completed).
- REQ-876 [always] **ENQ-5 Team Pipeline, Lead Ageing & Lost Reasons.**
  - Tabs: Overview · Pipeline · Ageing · Lost · Lead register.
  - Cubes: Open leads · Pipeline value · Booked · Lost · Average age.
  - Stacked stage bars per person, lost-reason bars, and the classic ageing bands (0–7, 8–30, 31–90, over 90 days, plus idle over 30 days).
  - Pipeline value = the sum of `budget_max` of open leads, labelled "Pipeline value (stated budgets)".
- REQ-877 [always] Every figure shall tie to its classic report for the same filters:
  - lead-funnel;
  - source-performance;
  - follow-ups;
  - response-time;
  - visit-register;
  - visit-conversion;
  - team-pipeline;
  - lead-ageing;
  - lost-leads;
  - lead-register.
- REQ-878 [always] Permissions: ENQ-1, 2, 3 and 5 need `reports.lead_funnel.view`; ENQ-4 needs `reports.site_visit_conversion.view`. Lead phone numbers show exactly as the classic lead-register shows them to that user.
- REQ-879 [always] All A1 shell rules and A2 REQ-776 apply. Rows open the lead (`/leads/:id`), the visit or the booking. Royal PDF/Excel get page x of y, filters and a Data sheet.
- REQ-880 [always] The Reports hub and the Powerful landing gain an "Inquiries" group in Topaz & champagne, with RC photos:
  - ENQ-1 leads;
  - ENQ-2 aerial;
  - ENQ-3 phone;
  - ENQ-4 visit;
  - ENQ-5 medal.
  - Live headlines: ENQ-1 "Inquiries this month" and ENQ-3 "Overdue follow-ups".
- REQ-881 [event] When a lead is created, changes stage, gets a follow-up, or a visit is booked or completed, the affected ENQ rows shall refresh at once.

## Quality requirements
```
Q-157  Tag: TieOut.Leads
       Scale: differences between ENQ figures and the 10 classic lead reports over a filter matrix (project × source × owner × period)
       Meter: automated tie-out
       Must: 0
Q-158  Tag: Speed.ReportScreen
       Scale: API p95 ms, ENQ-1…5, 1 user, volume DB (500 leads)
       Meter: 30 trials
       Must: ≤ 300
       Plan: ≤ 150
Q-159  Tag: Privacy
       Scale: P5 words in ENQ outputs for a no-P5 user; lead phones shown to a user the classic register would not show them to
       Meter: leak scan
       Must: 0
```
