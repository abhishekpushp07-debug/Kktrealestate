# Phase A3: flexible status engine, Building View, INV-1…5
The golden rules were read before and after each pocket. Baseline: phase-release-1 (live on billpe.com). Preview only.

## A3-0 Baselines (recorded at phase-release-1, before any change)
- **Harness golden:** extended in `tools/golden.py` and recorded at phase-release-1 (384 responses, noise 0). New parts:
  - inventory API golden (old paths): inventory summary; flats list × {all, Available, Hold, Booked, Blocked, hold-expiring}; block grid and block flats for the first 3 towers of each project; hold-register; landowner-share. Price-list, realised-rate, parking and inventory-status were already in the v3 matrix, with and without a project filter.
  - booking money golden: for 4 fixed Available flats with a cost (sorted by id), the wizard's `/flat-cost/{id}` and `/flat-cost/{id}/price` quote, then a `POST /bookings` save, then the booking ledger and schedule. All of this runs on the harness's scratch copy of the volume DB.
- **FIN/CUS golden:** re-recorded at phase-release-1 (396 responses).
- **Disclosure:** while probing the quote body I created one booking by mistake on the preview DB (flat 73d098df…, 21:52). I cancelled it at once with deduction 0, reason "A3-0 golden probe created by mistake (preview)". Live was untouched.

## A3-1 One status rule engine (`services/flat_status.py`)
- `PATCH /flats/{id}/status`, `POST /inventory/bulk` (hold/extend_hold/release/block/unblock) and `POST /blocks/{id}/bulk-status` now all go through `flat_status.change()`. Their old request and response shapes keep working. The bulk responses add `batch_id`, `undo_token`, `undo_expires_at` and `skipped_detail` (blocks).
- New `POST /api/inventory/status`: any-to-any among Available, Hold, Blocked and Not for sale, with:
  - Hold: an expiry (`expires_at` or `hold_days`) and a reason (master `reason_id`, or "Other" with a note);
  - Blocked and Not for sale: a reason;
  - optional `versions` per flat;
  - per-target permissions.
- New `POST /api/inventory/status/undo`: a 15 s token that restores status, hold and block only for flats whose version is unchanged since the batch.
- **Rules:**
  - Booked and Sold are never changed (skipped with LOCKED).
  - A version mismatch is skipped (VERSION).
  - **Atomic update:** each flat's update is conditional on (status, version), so a racing booking or edit makes it skip and nothing is overwritten.
  - Changing another user's hold needs `inventory.hold.release_any` (NOT_YOUR_HOLD). This now applies on the old bulk path too.
- **Audit:** each changed flat writes the existing event (`flat.held` / `flat.released` / `flat.blocked` / `flat.unblocked` / `flat.hold_extended` / `flat.status`) with `batch_id` and version.
- **Counters:** the tower and project unit counts are updated per change. The old inventory bulk path never updated them; now every path does.
- **New permission:** `inventory.hold.release_any` is registered. Admin and Super Admin hold all permissions. R1 sync grants it as a NEW default, not in the baseline. The route permissions, the permission matrix and the OpenAPI snapshot were regenerated.
- **Unchanged:** the expiry sweep, the 24 h warning, display masking and the landowner category (untouched code).

| proof | result |
|---|---|
| `tests/test_a3_status.py` (any-to-any, reasons and expiry required, Booked skipped, version skip, undo, others' hold, Q-149 race) | 5/5 standalone |
| Q-149 race: 20 parallel status batches + 10 parallel bookings on the same 30 flats | 0 booked flats changed; audit rows = applied changes (0 missing); every non-booked flat's final status = its last audited change (0 lost updates); tower counters match the flats |
| Replica set (`KKT_TXN_STRICT`): A3 tests + R2 booking race + inventory + hold expiry | 15/15 |
| Old-path tests (inventory, holds, publish hold, audit, undo, structure, phase 5) | 84 passed, 0 failed |
| Inventory + booking money golden vs phase-release-1 | 0 differences. The only harness differences (172) are the admin `permissions` list in `/api/bootstrap` gaining `inventory.hold.release_any` (one new code) |
| FIN/CUS golden | 396 responses: 0 differences |
