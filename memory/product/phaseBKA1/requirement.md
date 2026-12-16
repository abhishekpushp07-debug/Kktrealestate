# Phase BKA1 (MASTER_PLAN P06 + P07): inventory read + Present-mode data + price preview (owner-app API, read-only)

- Phase version: phase-bka1a (P06), phase-bka1b (P07). Two pockets, two branches.
- Builder: web_app_dev. Backend only, read-only routes. No website handler edits.
- Read first: /app/memory/product/phaseBKA/discovery.md and contract_design.md (D1, D2, D4, D5).
- Owner's need: "I present the particular flat to the customer." Masters stay website-only.

## P06 BKA1a: inventory read (reader lane)
- `GET /sales/projects`: projects in the person's scope (`ensure_project_access` / `project_scope_filter`), with the website's inventory summary counts.
- `GET /sales/projects/{id}/towers`: the blocks of a project in scope.
- `GET /sales/towers/{id}/grid`: the website's `/blocks/{id}/grid` result (the same shaping and masking via services.inventory.shape), with the `bookable_for` and `with_unavailable` params as the wizard uses them.
- `GET /sales/flats/{id}/card`: the website's `/inventory/flat-card/{flat}` result.
- Rights: `masters.project.view` (fresh); masked status unless `inventory.real_status.view`, exactly as the website.
- Cache: rights + scope + data stamp (the OA-DR pattern), or none if not needed for speed.
- Size: ≤ 60 KB per response. Big towers are paginated by floors if needed.

## P07 BKA1b: Present mode + price preview
- `GET /sales/flats/{id}/present`: the D4 projection only (display status, never real; no P5/hold detail/booking ids), plus project media (signed), CMS hero/video/virtual-tour/brochure/map, and the floor plan for the flat's floor range.
- `POST /sales/flats/{id}/present/cost-sheet` {payment_plan_id?}: the website's breakdown-preview at the list price, with no discount and cash-in-agreement ignored (Account only), pre-listed charges + GST, plus the schedule of the chosen applicable plan (or the first applicable). `COST_NOT_SET` and `PLAN_NOT_APPLICABLE` pass through.
- `POST /sales/flats/{id}/price` (PriceIn): the website's `price_for` for the booking wizard (not Present). Rights `sales.booking.create` or `masters.flat.view`, the same as the website. The P5/cash fields appear only when the person has the P5 right, exactly as the website shows them.
- `POST /sales/bookings/breakdown-preview` (BreakdownPreviewIn): the website handler (`sales.booking.create`).
- `GET /sales/flats/{id}/plans`: the applicable plans (the website rule).

## Requirements
- REQ-1485 [event] When a linked person opens projects/towers/grid/card, the server shall return exactly what the website returns to that person.
- REQ-1486 [unwanted] If a project is outside the person's scope, then the server shall answer 404.
- REQ-1487 [event] When Present data is asked, the server shall return only the customer-safe projection.
- REQ-1488 [unwanted] If the person has the real-status right, then Present data shall still show only the display status.
- REQ-1489 [event] When a Present cost sheet is asked, the server shall return the website's breakdown at the list price, Account only.
- REQ-1490 [state] While the company is locked, every sales route shall answer 409.
- REQ-1491 [always] No P5 figure or word shall appear in any Present response, nor in any response to a non-P5 person.

## Quality
```
Q-1454  Tag: Trust.SameAsWebsite
        Scale: field differences app vs website (grid, card, price, breakdown) for the same person
        Meter: lab, live-like + volume copies, every tower and 200 flats, P5 Owner + Account-only + a single-project person
        Must: 0
        Plan: 0
Q-1455  Tag: Privacy.Present
        Scale: forbidden fields/words in Present responses
        Meter: a lab scan over every flat's present + cost-sheet responses
        Must: 0
        Plan: 0
Q-1456  Tag: Speed.Website
        Scale: website p95 change while 10 phones browse the grid/cards/present
        Meter: the Q-252 method
        Must: ≤ 15 %
        Plan: ≤ 10 %
```
