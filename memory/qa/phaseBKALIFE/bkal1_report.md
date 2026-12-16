# BKA-LIFE L1 (`bkal1`, from `phase-release-12`): cancel, agreement signed (+ correct), agreement read, other-charges demand

The new router is `routers/owner_app_lifecycle.py`, under `/api/owner-app/v1/sales/bookings/{id}/…`. Each route calls the website's own handler in-process (`BK.cancel_booking`, `BK.mark_agreement_signed`, `BK.correct_agreement_signed`, `BK.demand_other_charge`, `AGR.agreement_card`), using the same owner-app pattern as BKA5a payments: the same rights, the same project scope, a PIN /unlock for writes (120 s, used once), the same idempotency and lock. There is no business logic of its own.
- Cancellation preview was already live from BKA3b. L1 first added a second copy of that route by mistake; it was removed, so there is one route.
- Agreement revisions: the website has no read route for them. `POST /agreement-revisions` is a write that revises amounts and is not in L1's write list. The revision history is `agreement_revisions` in the booking read, which the owner app already serves. Raised with root.

## Fresh-copy labs (every part on a new copy of the live data, lab server on :8092, `/root/ka/tools/bkal1_run.sh`)

| Q | What | Result | Must |
|---|---|---|---|
| Q-1570 Trust.SameAsWebsite | 42 twin pairs: website vs app on identical twin bookings, half `proportional`, half `p5_first` | **0 differences**; 23 refusals equal, 30 compared through rows | 0 ✓ |
|  | agreement-signed | 19 twins: 14 ok, 5 refused (p5_first: "Upload the signed agreement copy", the website's 422) | |
|  | agreement-signed/correct | 11 twins: 6 ok, 5 refused (409 NOT_SIGNED) | |
|  | cancel | 13 twins: 10 ok, 3 refused (a second cancel: 409 BOOKING_NOT_ACTIVE) | |
|  | other-charges demand | 10 twins: 0 ok, 10 refused (409 ALREADY_DEMANDED), see WB-L1b | |
| Q-1571 Money.Double | 50 phone+phone races, 50 phone+web races, 100 replays | 0 doubles, 0 bad replays | 0 ✓ |
| Q-1572 Numbers.GapFree | gap check after every part | 0 gaps | 0 ✓ |
| Q-1573 Money.FIN | copies W (website) and A (app) after the same L1 writes: FIN golden diff + universal / statuses | 396 responses: **0 differences**, 0 added fields, 19 order-only (tied sort keys, as in BKA5a). Laws 41/41 on both. Statuses equal. Universal: 23 keys, 0 differences after canon | 0; 41/41 ✓ |
| Q-1574 Exposure.P5 | 120 app answers checked for P5 | 0 extra | 0 ✓ |
| Q-1575 Speed.Website | phase total, measured in L3 | n/a in L1 | |

- In 18 of 60 requested pairs, customer creation was rate-limited (120 per 60 s, the website's own limit), so those pairs were skipped and 42 were compared. Every route still has ≥ 10 twins.
- The lab sets billing rules through the website (`PATCH /api/projects`) and waits out a 429 Retry-After.

## Website observations (recorded, not fixed: neither is a security or money leak)
- **WB-L1a:** the old `agreement-signed` action can never mark a `p5_first` booking. Its body has no paper field, and REQ-535 needs the signed copy. This is by design ("also via the old action"); the app gives the same 422.
- **WB-L1b:** `other-charges/demand` can't succeed on any current booking. A v2 booking's only other-charge line (GST) is raised at booking or by stage, so the route is refused ALREADY_DEMANDED. Preview has 0 undemanded lines on Active bookings. The success path only exists for lines from the older booking model. The app passes on the website's 409 unchanged.

## Suite
- See the tail of this file (one full suite, 4 shards).
- A first shard-1 failure in `test_oa0_docs::test_only_live_routes_are_live` showed the L1 routes were missing from the contract. They were added to `tools/owner_app_docs.py` and the contract was regenerated; the test passes.

### Full suite (4 shards × 1 worker, private mongod, 2026-12-16)
- shard 1: first run 1 failed / 549 passed (`test_oa0_docs`: the L1 routes were not in the contract), fixed, then re-run: **550 passed**
- shard 2: 449 passed, 5 skipped · shard 3: 449 passed, 3 skipped · shard 4: 589 passed, 6 skipped
