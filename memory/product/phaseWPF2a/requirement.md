# Phase WPF2a: website money/stock writes respect project scope (security fix, batch 1)

- Phase version: phase-wpf2a. Builder: web_app_dev. Branch `wpf2a` from phase-imp1, in its own worktree. Backend only.
- Why: the PAY1 probe (memory/qa/phasePAY1/pay1_report.md) found website write routes that never check the person's project scope. A one-project person acted on another project's records:
  - refund pay: 200, paid + audit row;
  - waiver approve: 200;
  - waiver cancel: 200;
  - waiver reject: no check in the code;
  - parking detach: 200.
  Found by code scan, not probed yet: project loans, milestones, construction undo/plan, cash-book (roznamcha) undo.
- The rule is the same as WPS and PAY1: outside the scope → 404, nothing written. Inside the scope → exactly as before.
- Change: each listed handler calls the website's own `ensure_project_access` for the record's project, right after loading the record, before any write. No money, P5, ledger, approval-flow or audit logic changes.
- The code-scanned routes: seed records on the lab copy first (with the website's own routes) and probe them. Fix only the ones the probe proves open. Write the ones you prove already closed into the report.
- If a route's record has no project (company-level by design, e.g. a company-wide cash-book entry), do not invent a rule. Leave it and list it, with the reason.
- Owner-app: none of these routes are wrapped yet. Nothing changes there.

## Requirements
- REQ-1570 [unwanted] If a person whose scope excludes the record's project calls refund pay, waiver approve, waiver reject or waiver cancel, then the server shall answer 404 and write nothing.
- REQ-1571 [unwanted] If a person whose scope excludes the slot's project calls parking detach, then the server shall answer 404 and write nothing.
- REQ-1572 [unwanted] If a probe proves a loan, milestone, construction or cash-book write open across projects, then the fix shall make it answer 404 and write nothing.
- REQ-1573 [event] When a person whose scope includes the project calls any of these routes, the server shall behave exactly as before WPF2a.

## Quality
```
Q-1520  Tag: Exposure.CrossProjectWrite
        Scale: successful writes outside the person's scope, over every route in this pocket
        Meter: lab on a fresh live-like copy with seeded records; one-project, two-project and all-projects people × in/out of scope
        Must: 0
        Plan: 0
Q-1521  Tag: Trust.Unchanged
        Scale: differences for in-scope calls before vs after (status, body without request_id, records, ledger, audit)
        Meter: two identical copies (phase-imp1 vs phase-wpf2a), ≥ 5 in-scope calls per route, Owner + Accounts + a one-project person
        Must: 0
        Plan: 0
```
