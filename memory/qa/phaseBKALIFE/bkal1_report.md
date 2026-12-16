# BKA-LIFE L1 (`bkal1`, from `phase-release-12`): cancel, agreement signed (+ correct), agreement read, other-charges demand

The new router is `routers/owner_app_lifecycle.py`, under `/api/owner-app/v1/sales/bookings/{id}/…`. Each route calls the website's own handler in-process (`BK.cancel_booking`, `BK.mark_agreement_signed`, `BK.correct_agreement_signed`, `BK.demand_other_charge`, `AGR.agreement_card`), using the same owner-app pattern as BKA5a payments: the same rights, the same project scope, a PIN /unlock for writes (120 s, used once), the same idempotency and lock. There is no business logic of its own.
- Cancellation preview was already live from BKA3b. L1 first added a second copy of that route by mistake; it was removed, so there is one route.
- Agreement revisions: the website has no read route for them. `POST /agreement-revisions` is a write that revises amounts and is not in L1's write list. The revision history is `agreement_revisions` in the booking read, which the owner app already serves. Raised with root.

## Fresh-copy labs (final run after the 03:42 pod wipe and the rebase onto 12.0.1; each part on a new copy of the live data, lab server :8092, `/root/ka/tools/bkal1_run.sh`; the cut runs are not counted)

| Q | What | Result | Must |
|---|---|---|---|
| Q-1570 Trust.SameAsWebsite | 66 twin pairs, website vs app on identical twin bookings | **0 differences**; 32 refusals equal; 47 compared through rows | 0 ✓ |
|  | agreement-signed | 22 twins: 12 ok, 10 refused (p5_first: the website's 422 "Upload the signed agreement copy") | |
|  | agreement-signed/correct | 13 twins: 5 ok, 8 refused (409 NOT_SIGNED) | |
|  | other-charges demand | 27 twins: **17 real demands**, 10 refused (409 ALREADY_DEMANDED) | |
|  | cancel | 17 twins: 13 ok, 4 refused (a second cancel: 409 BOOKING_NOT_ACTIVE) | |
| Q-1571 Money.Double | 50 phone+phone cancel races, 50 phone+web, 100 replays | 0 doubles, 0 bad replays | 0 ✓ |
| Q-1572 Numbers.GapFree | gap check after every part | 0 gaps | 0 ✓ |
| Q-1573 Money.FIN | copies W (website) and A (app) after the same L1 writes: FIN golden diff + universal / statuses | Laws 41/41 on both. Statuses equal. Universal: 23 keys, 0 differences. FIN golden, 396 responses: **12 differences, all the same tie** (see WB-L1c), 0 added fields, 47 order-only | 0, see WB-L1c |
| Q-1574 Exposure.P5 | 120 app answers checked for P5: Owner, Accounts without P5, Sales, and Partner (the one-project person) | 0 extra | 0 ✓ |
| Q-1575 Speed.Website | phase total, measured in L3 | n/a in L1 | |

- **Real demand twins (root 2026-12-16):** the lab makes undemanded lines the website's own way. A v2 booking's only other-charge line is GST, timed "stage" when the booking has a plan, and every existing plan bills 10 % at booking, so the line is always demanded at booking.
  - So the lab creates, per tower, a plan through **Masters → Tower payment plans** (`POST /api/tower-payment-plans`): "Lab: all on the last stage", 100 % on the tower's last stage, nothing due at booking.
  - Twins booked on that plan raise 0 %, so their GST line stays undemanded until the Owner demands it by hand, which is the route under test.
  - On a tower whose last stage is already done, the line is demanded at booking, and those pairs count as refusals.
  - This is on the lab copy only.
- `enough()` waits out the website's customer limit (120 per 60 s) and tops up, so every part gets its full count.

## Website observations (recorded, not fixed: neither is a security or money leak)
- **WB-L1a:** the old `agreement-signed` action can never mark a `p5_first` booking. Its body has no paper field, and REQ-535 needs the signed copy. This is by design ("also via the old action"); the app gives the same 422.
- **WB-L1b:** `other-charges/demand` can't succeed on any current booking. A v2 booking's only other-charge line (GST) is raised at booking or by stage, so the route is refused ALREADY_DEMANDED. Preview has 0 undemanded lines on Active bookings. The success path only exists for lines from the older booking model. The app passes on the website's 409 unchanged.

- **WB-L1c (recorded, not fixed: no money or security leak):** the FIN-2 insight "X brought the most: N %" picks by row order when two payment modes tie (here NEFT / RTGS and Cheque at 50 % each). The same data can then read "NEFT / RTGS brought the most" on one copy and "Cheque brought the most" on the other. The rows, amounts and shares are equal, and every other difference in that run is order-only (tied sort keys). The 12 Q-1573 differences are all this one sentence: FIN-2 views × 2 people × JSON / PDF / xlsx. The L1 writes don't change payment modes, so this is the tie in the lab copy's own data.

## Suite
- See the tail of this file (one full suite, 4 shards).
- A first shard-1 failure in `test_oa0_docs::test_only_live_routes_are_live` showed the L1 routes were missing from the contract. They were added to `tools/owner_app_docs.py` and the contract was regenerated; the test passes.

### Full suite (4 shards × 1 worker, private mongod, 2026-12-16)
- shard 1: first run 1 failed / 549 passed (`test_oa0_docs`: the L1 routes were not in the contract), fixed, then re-run: **550 passed**
- shard 2: 449 passed, 5 skipped · shard 3: 449 passed, 3 skipped · shard 4: 589 passed, 6 skipped
