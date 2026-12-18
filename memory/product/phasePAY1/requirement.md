# Phase PAY1: website cheque clear/bounce/reverse respect project scope (security fix)

- Phase version: phase-pay1. Builder: web_app_dev. Branch `pay1` from phase-bka5a, in its own worktree. Backend only.
- Why: the BKA5a lab found that `/api/payments/{id}/clear`, `/bounce` and `/reverse` never check the person's project scope. A one-project person with the clear right cleared another project's cheque (200, Cleared). The owner-app wrappers already answer 404. The website must match the rest of the website (WPS rule: outside the scope → 404).
- Change: in routers/payments.py, each of the 3 handlers calls the website's own `ensure_project_access` for the payment's booking project, at the same point the other payment routes do, before any write. Nothing else in those handlers changes: no money, P5, allocation, ledger or audit logic.
- Measure only, change nothing more: probe every other website money write (refunds, credit notes, demand waivers/edits, cancellation, transfer, swap, the parking attach/detach, and any route with a project-bearing id) for the same gap. List the findings, ranked, in the WPF2 backlog.
- After PAY1: re-run BKA5a's read/write parity for clear/bounce/reverse. The app and the website are now equal, so the 404 difference is retired.

## Requirements
- REQ-1560 [unwanted] If a person whose project scope excludes the payment's project calls clear, bounce or reverse on the website, then the server shall answer 404 and write nothing.
- REQ-1561 [event] When a person whose scope includes the project calls clear, bounce or reverse, the server shall behave exactly as before PAY1.
- REQ-1562 [always] The owner-app wrappers for clear, bounce and reverse shall answer exactly as the website does after PAY1.

## Quality
```
Q-1510  Tag: Exposure.CrossProjectWrite
        Scale: successful clear/bounce/reverse outside the person's scope
        Meter: lab, 3 routes × (one-project person, two-project person, all-projects person) × in/out of scope, on a live-like copy
        Must: 0
        Plan: 0
Q-1511  Tag: Trust.Unchanged
        Scale: differences for in-scope calls before vs after (status, body without request_id, ledger, audit, receipt state)
        Meter: lab twins, 30 in-scope calls (Owner, Accounts, one-project person)
        Must: 0
        Plan: 0
```
