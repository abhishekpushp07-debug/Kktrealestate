# Phase REF1: refunds owed counted right + no silent caps (website/backend) → release 12.2.12

- Version: phase-ref1. Builder: web_app_dev. Branch + worktree on /var/lib/kkt_lab; main frozen until the gate.
- Owner rule (2026-12-21): all current data is test data and is deleted before the 15 Jan 2027 launch → fix RULES, not data. Keep it simple.
- Found by ORD5 (memory/qa/phaseORD5/ord5_report.md §"NEW VALUE"): Universal builds `refunds = {booking_id: refund}` over ALL refund documents including split children, so the last one read wins; `refunds_owed()` then uses that one document. A Paid refund paid in parts can show as owed (₹3,10,278 on the copy).

## Pockets
1. **REF1, one refund rule:** one shared function decides, per cancelled booking, "refund due", "refund paid" and "refund owed" from the refund records by the classic Cancellations rule (the parent refund; its amount_total; Paid parts summed; split children never counted as separate refunds). Universal (`reports_universal/engine.py` refunds/refunds_owed and every preset/section using it), the classic Cancellations report, the owner app (UNI-BOOK and any refund figure) and exports all use it. Where 2+ non-Paid parent refunds exist, the status shown follows a written rule (interpreted: the latest by created time, ties by refund number).
2. **CAP1, no silent caps:** unsorted capped reads found by ORD5 (cancellations `.to_list(500)`, sales-leads `.to_list(5000)`, payment-plan-assignments `.to_list(500)`, project-structure flats `.to_list(20000)`, outstanding top-N heap at REPORT_VIEW_MAX) either read everything they need (sorted) or, where a cap is a real page size, sort in the DB first and say "showing N of M" on screen. Capacity target: the owner's plan of 10,000 staff and large projects; a list must never silently drop rows.

## Rules
- Figures change only where the old rule was wrong: refunds owed/paid on bookings with split or multiple refunds; lists that were cut by a cap. Every FIN golden / Universal difference is listed and explained by one of those two causes; anything else → stop.
- Tests: a fixture with (a) one Paid refund split into 2 parts, (b) one Pending refund, (c) two non-Paid refunds, (d) > cap rows for each capped list. Fails on 12.2.11, passes on 12.2.12.
- Gate as 12.2.11 (sa + rs, FIN/Universal, 3-boot twin, reverse-read probe on the touched routes, tieout, boot both ways, merge_check, tags phase-ref1 + phase-release-12.2.12, OB2, Hinglish owner note).

## Functional requirements
- REQ-1866 [always] Every report and app screen shall compute a cancelled booking's refund due, paid and owed with the one shared refund rule.
- REQ-1867 [unwanted] If a Paid refund was paid in parts, then no report shall show any part of it as owed.
- REQ-1868 [state] While a booking has two or more non-Paid refunds, the refund status shall follow the written rule.
- REQ-1869 [always] No list or report shall drop rows because of a read cap without saying "showing N of M".

## Quality requirements
```
Q-1736  Tag: REF.Truth
        Scale: refund owed/paid figures that disagree with the refund records, on the REF1 fixture, across all reports + app
        Meter: fixture test + reverse-read probe
        Must: 0
        Plan: 0
Q-1737  Tag: CAP.None
        Scale: rows silently dropped on the > cap fixture, per capped list
        Meter: fixture test
        Must: 0
        Plan: 0
```
