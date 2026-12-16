# Phase A6: Powerful Reports · Sales & Bookings (SAL-1 … SAL-5)

Version: phase-a6

## Goal
Five royal Sales & Bookings reports in **Rose & gold**:
- the booking register;
- sales pace and stock left;
- discounts and price changes;
- each sales person's results;
- which bookings are healthy, on watch or at risk, and why.

These are the first five "Insights" reports. The owner asked for at least 20 tonight, so they are planned now, from the approved list in `reports_plan_v3.md` §4.

## Owner words
- 2026-11-29 night: "Build at least 20 reports … The rest, you know better. Give your best."
- The plan approved on 2026-11-27: `reports_plan_v3.md` §4, Sales & Bookings (Rose & gold): "Booking register · Sales summary & velocity · Discounts & price changes · Sales team performance · Booking health".

## Facts found in the code (2026-11-29)
- **Classic reports** (`reports_v3/bookings.py`):
  - `booking-register`: list value, discount, discount %, agreement state, days to sign, % billed / received.
  - `sales-summary`: month × project × type; bookings, agreement value, list value, discount, area, average rate.
  - `sales-velocity`: units per month, the last 12 months, months of stock left.
  - `discount-register` (legacy).
  - `sales-team` (legacy).
  - `realised-rate`.
  - `booking-health`: At risk = days overdue > 60 or billed − received gap > 20 %; Watch = days overdue > 0 or gap > 5 %; otherwise Healthy, with a "why".
  - `transfers` (changes): a per-booking change history, including `discount_events`.
- **Permissions:**
  - `reports.sales_team.view`: booking-register, sales-summary, sales-team, realised-rate;
  - `reports.inventory.view`: sales-velocity;
  - `reports.discount_register.view`: discount-register;
  - `reports.outstanding.view`: booking-health.
- **Bookings:**
  - `booking_date`, `status` (Active / Completed / Cancelled), `sales_user_id`, `broker_name`, `agreement_value_paise`;
  - `account_agreed_paise` and `cash_agreed_paise` (the P5 split);
  - `plan_acceptance.accepted_on`;
  - `discount {list_paise, agreed_paise, amount_paise, percent, reason, recorded_by, on}`.
  - There is no discount approver field.
- **Rate cards:** `db.rate_cards` (Draft → Active → Superseded):
  - `activated_at`, `superseded_by`, `effective_from`;
  - `rates[]` per flat type;
  - `applied_at` and `applied_count`;
  - an audit entry for each action.

## Functional requirements
- REQ-886 [always] **SAL-1 Booking Register.**
  - Tabs: Overview · Monthly · Register · Agreements · Insights.
  - Cubes: Bookings · ₹ booked · Average ticket · Agreement signed % · Cancelled.
  - The hero is monthly bookings bars (units and ₹).
  - The register equals the classic booking-register.
- REQ-887 [always] **SAL-2 Sales Summary & Velocity.**
  - Tabs: Overview · Monthly · By project & type · Velocity · Table.
  - Cubes: Units this month · ₹ this month · Units per month (12-month average) · Months of stock left · Average rate.
  - A 12-month trend line.
  - Figures equal the classic sales-summary and sales-velocity.
- REQ-888 [always] **SAL-3 Discounts & Price Changes.**
  - Tabs: Overview · Discounts · By reason & person · Price changes · Table.
  - Cubes: Discount ₹ · Average discount % · Bookings with discount · Rate-card changes.
  - Discount rows show booking, list, agreed, discount ₹ and %, reason, sales person and "Recorded by". There is no approver field, so the report never says "approved by". Later discount changes come from `discount_events`.
  - The Price changes tab is a timeline per project of rate cards: activated date, rate per flat type, change vs the previous card in ₹ and %, applied date, and flats applied.
  - Figures equal the classic discount-register.
- REQ-889 [always] **SAL-4 Sales Team Performance.**
  - Tabs: Overview · People · Conversion · Collections · Table.
  - Per sales person: bookings, ₹ booked, average discount %, cancellations, leads assigned → booked % (from leads), and received ₹ on their bookings.
  - Figures equal the classic sales-team report and ENQ-5 for the same people.
- REQ-890 [always] **SAL-5 Booking Health.**
  - Tabs: Overview · At risk · Watch · Healthy · Table.
  - Cubes: Healthy · Watch · At risk · Agreement pending · KYC incomplete.
  - Uses the classic booking-health rule and its "why".
  - Band bars per project and tower.
  - Rows open the booking.
  - Figures equal the classic booking-health report.
- REQ-891 [unwanted] For a user without P5 permission:
  - ₹ booked and Average ticket shall use the Agreement value;
  - list value, discount ₹ and %, average rate and every other deal-derived figure shall be hidden (REQ-854 rule).
  - In SAL-3 they see only the Price changes tab.
  - Received ₹ is the Account share only.
  - No P5 word or hint appears.
- REQ-892 [always] Permissions (REQ-771 rule):
  - SAL-1 and SAL-4 need `reports.sales_team.view`;
  - SAL-2 needs `reports.sales_team.view`, and its Velocity tab also needs `reports.inventory.view`;
  - SAL-3 needs `reports.discount_register.view`;
  - SAL-5 needs `reports.outstanding.view`.
- REQ-893 [always] All A1 shell rules and A2 REQ-776 apply. Royal PDF/Excel get page x of y, filters and a Data sheet.
- REQ-894 [always] The Reports hub and the Powerful landing gain a "Sales & Bookings" group in Rose & gold, with RC photos:
  - SAL-1 keys;
  - SAL-2 forecast;
  - SAL-3 price tag;
  - SAL-4 medal;
  - SAL-5 agreement.
  - Live headlines: SAL-1 "Bookings this month" and SAL-5 "At risk N".
  - The Universal hero stays the largest and most royal card.
- REQ-895 [event] When a booking is created, cancelled, discounted, or receives a receipt, or a rate card is activated or applied, the affected SAL rows shall refresh at once.

## Quality requirements
```
Q-160  Tag: TieOut.Sales
       Scale: paisa or count differences: SAL vs booking-register / sales-summary / sales-velocity / discount-register / sales-team / booking-health / FIN-1, over a filter matrix
       Meter: automated tie-out
       Must: 0
Q-161  Tag: Speed.ReportScreen
       Scale: API p95 ms, SAL-1…5, 1 user, volume DB
       Meter: 30 trials
       Must: ≤ 300
       Plan: ≤ 150
Q-162  Tag: Privacy.P5
       Scale: P5 or deal-derived values, counts or labels in SAL outputs for a no-P5 user
       Meter: leak scan
       Must: 0
```
