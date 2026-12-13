# Phase BKA1b (MASTER_PLAN P07): Present mode + price preview (report)

- Branch `bka1b` from phase-bka1a, because it extends the /sales lane. Code commits be8cf9a + fbb498f (the cache) + 5c82c48 (format). Tag `phase-bka1b`. Not on main; ships with R12.
- Routes (routers/owner_app_present.py, `/api/owner-app/v1/sales`; device key + reader limit + 409 while locked, as P06):

| App route | What it is | Rights |
|---|---|---|
| `GET /flats/{id}/present` | **allow-list** `PresentOut` (pydantic, extra="forbid"), built field by field. Sources: `inventory.flat_card` called as a display-status viewer (`display_viewer` drops inventory.real_status.view, so even the Owner gets the display status, REQ-1488; Hidden → 404); the flat's `price_paise` as the list price; `projects.list_photos` (URLs through `project_media.signed`); `cms.project_website` (hero/video/tour/brochure id/map only); `blocks.get_block`'s floor plan for the flat's floor (range, template name, positions → type name/code/bhk) | masters.project.view + scope |
| `POST /flats/{id}/present/cost-sheet {payment_plan_id?}` | **allow-list** `CostSheetOut`: `bookings.breakdown_preview(flat, agreement_value = list price, has_plan)`, i.e. pre-listed charges + GST, Account only, no discount; plus the chosen applicable plan's schedule (`construction.applicable_plans`; default the first) and the list of applicable plans | sales.booking.create (your ruling) + scope |
| `POST /flats/{id}/price` (PriceIn) | `flat_cost.price_preview`. P5 person: the website's answer as is. **Without the P5 right: p5 = 0 is sent for them, a P5 split or cash-in-agreement "include" → 403, and the P5 keys (p5, total_p5, cash_in_agreement, agreement_base) are left out (REQ-1491)** | sales.booking.create or masters.flat.view |
| `POST /bookings/breakdown-preview` | `bookings.breakdown_preview` + the scope (404) | sales.booking.create |
| `GET /flats/{id}/plans` | `construction.block_payment_plans` for the flat's tower + the scope | masters.payment_plan.view |

- Choices to confirm:
  - (1) The cost sheet's "list price" is the flat's `price_paise`, the same figure the grid and Present show. COST_NOT_SET uses price_for's own gate (cost not ready / no price) and message.
  - (2) Cost-sheet: a plan id that isn't applicable → 409 PLAN_NOT_APPLICABLE, with the booking route's own message.
  - (3) The price route's Account-only rule is a deliberate difference from the website. The website's /flat-cost/{id}/price answers p5 / total_p5 to anyone with its route right; only its screen hides them.
- Found: `blocks.get_block`'s response_model (BlocksOut, extra="ignore") drops `floor_plans`, so the website's GET /blocks/{id} never sends them. Present reads the handler's own dict before that step.

| Check | Result |
|---|---|
| Q-1454 (P07) live-like copy: price (40 flats; owner as sent, accounts Account-only = the website's answer minus the P5 keys), breakdown-preview, plans, and every flat's cost sheet vs the website's breakdown-preview at the list price, for owner and accounts | **528 compared, 0 differences** (line_id is a fresh id on every website call, so it is set aside) |
| Q-1454 volume copy | **3,240 compared, 0 differences** |
| Q-1455: every flat's present + cost sheet (as the Owner): only the allow-list keys; no P5/cash/hold/held/booking/customer/discount/version/reason/display_override/inventory_state word; no booking id/number, customer name, hold note/reason or hold-reason name | **0 hits**: live-like 421 answers (237 present + 144 sheets + 40 Account-only prices), volume 3,706 (2,166 present + 1,500 sheets + 40 prices). Words in flat number/tower/status are not counted: a villa is named "P5", and "Hold" is a display status |
| REQ-1488: 3 real Booked/Hold flats given a display override (shown as Available), on both copies | Present.status = the display status for every flat (0 mismatches) |
| Split refused for a non-P5 person / allowed for the Owner | 403 / 200 |
| COST_NOT_SET / PLAN_NOT_APPLICABLE | 409 / 409 |
| Lock (live-like copy) | 409 on the sales routes; 200 after unlock |
| Q-1454/Q-1455 re-run with the cache | live-like 528 / 0 differences, 421 scanned / 0 hits; volume 3,240 / 0, 3,706 / 0 (on the volume run the website sessions are signed in again on 401) |
| Q-1456, Present = 25 % of the phone mix, **before the cache** | b1 +11.4 % (control +4.5), b2 +16.2 % (control +21.4, base 63.0 ms: noisy). One Present = card 7.9 + photos 5.9 + cms 6.4 + get_block 9.1 ms of website handler work |
| Q-1456 **with the cache** (your ruling: per project photos + CMS, per block floor plans, key = company + project/block + data stamp, ≤ 30 s; rights/scope first, flat parts uncached) — 4 trials, all reported | c1 +14.7 % (control +13.4, base 60.5), c2 +17.7 % (control +10.9, base 64.0), c2′ +11.0 % (control −0.3, base 58.2), c3 +11.8 % (control +3.1, base 51.8). **Median +13.25 %: Must ≤ 15 met, Plan ≤ 10 missed.** A Present now costs what a card costs (median 9.8 ms each); P06 alone was +8.0 / +9.2 % on a quieter pod (base 52 ms) |
| Photo URL validity in the cache | `project_media.media_sig` is an HMAC with no expiry, so a cached signed URL stays valid indefinitely (≥ 2× TTL) |
| Stamp invalidation | unit test (a changed data stamp rebuilds at once; same stamp builds once); lab: a website CMS edit (PATCH hero_images) shows in Present after **0.0 s** on both copies |
| Targeted: bka1b_present (no key → 401, allow-list models forbid extras, the D4 field list, display viewer, the Account-only price rule, the cache follows the stamp, OpenAPI), bka1a_sales, permission matrix, mc0, openapi snapshot, error registry, oa0 docs, oadoc, import hygiene/isolation, lab db guard, audit history, oa1, oa2 | **82 passed** |
| Full suite (sa 4×1, bka1b tree) | **1,762 passed / 0 failed** (422 + 435 + 347 + 558; skipped 8 + 2 + 4 + 0). The first shard-2 run failed only on test_format_gate (ruff format + one 160+ char line in tools/owner_app_docs.py); fixed in 5c82c48, shard 2 re-run |

- Your ruling: Plan ≤ 10 % is recorded as **missed**, and Must ≤ 15 % as met by the median of the 4 cached trials. No grid cache now: the grid is a website-shared shape. "Grid cache" is noted as R12-load / S1 input.
- **Known change to come (WP5 ruling B, 2026-12-14):** P5 at the booking level is booking-staff data by design (overview.md F-79). The app's `POST /sales/flats/{id}/price` is Account-only for people without the P5 right (stricter than the website). It gets website parity in BKA3c, where people with the booking right see and enter the split. Present and the Present cost sheet stay P5-free, always.
