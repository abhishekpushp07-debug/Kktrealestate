# Phase BKA3d (MASTER_PLAN P11): bookings read on the owner-app API

- Phase version: phase-bka3d. Builder: web_app_dev, branch `bka3d` from phase-bka3c. Backend only, read-only (reader lane).
- Read first: phaseBKA/discovery.md (Post-booking), contract_design.md (D1, D2, D5), FORK_GUIDE "P5 visibility" (WP5 B: booking-level P5 follows route rights; company-wide P5 reports need the P5 right).

## Decisions
- Thin wrappers over the website handlers, in-process, with each route's own require() re-run, and response_model validation where the website applies it:
  - `GET /sales/bookings` (list: search, filters, pagination as the website);
  - `GET /sales/bookings/{id}` (detail);
  - `/actions` (the allowed actions + refusal reasons, unchanged);
  - `/plan-timeline`;
  - `/ledger` (`finance.ledger.view`);
  - `/cash-band` (P5, exactly the website's rule);
  - `/demands`;
  - `/bundle`;
  - `/cancellation-preview`;
  - `/refunds`.
- Scope: `ensure_project_access` as the website (404 outside the scope). The WPS fixes are already in the base.
- Size: ≤ 60 KB per answer. Long lists are paginated (the website's cursor/page; the ledger's lines split by pages if needed, without changing the totals).
- Cache: none unless speed demands it (then the OA-DR pattern, rights + scope + stamp), and say so first.
- Report drill links: drill rows (OA-DR) that point at a booking get a `booking_id` the app can open with this route. No change to the drill tokens or rows.
- Errors pass through unchanged.

## Requirements
- REQ-1519 [event] When a linked person opens a bookings list or detail, the server shall return exactly what the website returns to that person.
- REQ-1520 [unwanted] If a booking is outside the person's project scope, then the server shall answer 404.
- REQ-1521 [state] While the person lacks the ledger right, the ledger route shall refuse as the website does.
- REQ-1522 [state] While the company is locked, every route shall answer 409.

## Quality
```
Q-1473  Tag: Trust.SameAsWebsite
        Scale: differences app vs website for list/detail/actions/timeline/ledger/cash-band/demands/bundle/cancellation-preview/refunds
        Meter: lab, every booking on the live-like copy + 300 on volume, for Owner, Accounts, Sales and a one-project person
        Must: 0
        Plan: 0
Q-1474  Tag: Size
        Scale: answers over 60 KB
        Meter: the same lab
        Must: 0
        Plan: 0
Q-1475  Tag: Speed.Website
        Scale: website p95 change while 10 phones read bookings
        Meter: the Q-252 method with the website control at the same mix; app ≤ control + 5 points
        Must: ≤ 15 %
        Plan: ≤ 10 %
```
