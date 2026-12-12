# BKA contract design (MASTER_PLAN P05). The orchestrator's decisions, 2026-12-12

Inputs: discovery.md, plus the follow-up read of the schemas/actions/media/holds/owner-app lane (explore_agent, 2026-12-12).

## D1 How app writes reuse the website (no new business logic)
- Every app business route is a **thin wrapper**: owner-app auth → website rights check → **call the website's own handler or service function in-process** with the same Pydantic body model and `web_user(user)` → map the response.
  - Booking create: `create_booking` logic is inline in its route (bookings.py:312-720). The wrapper calls that handler function directly, with the request and web_user; it doesn't copy it.
  - Payments: the wrapper calls `_post_payment` under `booking_lock`, exactly as `post_payment` does.
  - Customer create, holds and actions: the same pattern.
- **No website handler is edited** in BKA pockets. If a handler can't be called in-process without an edit, that becomes its own small refactor pocket, with an A/B proof that the website's responses and DB effects are byte-equal (the oabk_web_ab method).
- Body models are imported from the website routers (BookingIn, PriceIn, PaymentIn, CustomerIn, StatusIn…), never redefined.

## D2 Routes (prefix `/api/owner-app/v1/sales`)
- Read (reader lane):
  - projects, towers, `/towers/{id}/grid`, `/flats/{id}/card`;
  - `/flats/{id}/present`;
  - `/flats/{id}/price` (POST: the PriceIn preview), `/bookings/breakdown-preview`;
  - customers search/check-duplicate/detail;
  - masters lookups needed by forms (payment modes, bank accounts, hold reasons, plans, sales users), read-only;
  - bookings list/detail/actions/timeline/ledger/demands/bundle/cancellation-preview.
- Write (a new **writer** lane):
  - customers create/patch, KYC upload/attach;
  - holds (status, undo);
  - booking create;
  - payments (allocation-preview is read; create is write);
  - lifecycle actions offered by `/actions`.

## D3 Writer lane and safety
- `writer` = `device` + **fresh rights on every call** (no cached rights) + the company scope + Emergency Lock (409, nothing written) + its own rate limit: 30 writes/min per link and a per-process cap, giving 429 SLOW_DOWN + Retry-After.
- **Idempotency:** every write needs an `Idempotency-Key` from the app (a UUID per user action). The server stores (link, key) → the final response for 24 h. A replay returns the same response and doesn't write again. Payments also keep the website's own idempotency dependency.
- **All-or-nothing:** website handlers are `@transactional`, so a lock or panic mid-call leaves either the full write or none. A lab proves this.
- **Audit:** the existing audit/history rows get the existing owner-app "via app" tag (as OA-BK), with no new audit fields.
- **Non-home companies:** the routes don't exist (the owner-app rule).
- OpenAPI follows the owner-app convention.
- **PIN freshness:** the app re-asks the PIN before money writes (booking create, payment, cancel/refund). The builder states in P05's reply whether the server can verify a recent PIN (e.g. via the existing /unlock flow) without new secrets. If it can, require it server-side for money writes.

## D4 Present mode (customer-safe) projection
- `/flats/{id}/present` returns only:
  - flat_number, floor_label, tower name, flat type, area (saleable else super built-up), facing, is_corner;
  - **display status** (never the real status, even for privileged viewers);
  - list price;
  - project photos (signed), and the CMS `hero_images`, `video_urls`, `virtual_tour_urls`, `brochure_document_id` and `map_embed_url`;
  - the floor plan for the flat's floor range (block `floor_plans` / template).
- Never: P5/cash, account split, hold detail (who/for/why), booking ids, other customers, internal reasons, discounts, version.
- The **present cost sheet** = the website's breakdown-preview at the list price, with no discount and no cash-in-agreement (Account only), its pre-listed charges and GST, plus the plan schedule for an applicable plan the user picks.
- The app's Present mode shows only this projection. Leaving it asks the PIN.

## D5 Errors
- The website's error codes pass through unchanged (FLAT_NOT_AVAILABLE, FLAT_HELD_BY_OTHER, COST_NOT_SET, PRICE_REQUIRED, PLAN_NOT_APPLICABLE, DUPLICATE_PHONE, P5_NOT_FOR_ACCOUNT, SHARE_MISMATCH, 409 "was just taken"…), plus the owner-app codes (409 LOCKED, 429 SLOW_DOWN, 401).
- The app maps each one to plain English.

## D6 Not in the app
- Masters setup (projects/blocks/flats/flat_cost/pricing/plans/milestones/parking setup/charge types/payment modes/banks/hold reasons/CMS editing), Settings, Users, roles. These are read-only lookups at most.

## D7 Pocket order (server)
P06 BKA1a inventory read → P07 BKA1b present + price preview → P08 customers → P09 holds → P10 booking create → P11 bookings read → P12 payments → P13 documents → P14 lifecycle → P15 write security (labs over everything). Each pocket is its own branch/tag. All of them ship together in R12.
