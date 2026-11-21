# Phase 3J state (resume here after a pod restart)
- [x] engine `services/price_model.py`, booking lines `services/price_booking.py`, router `routers/flat_cost.py`, booking create `price` path (tamper/zero-account/PRICE_REQUIRED), guarded parking attach
- [x] tests: `tests/test_phase3j_pricing.py` (32-case table + refusals), `tests/test_phase3j_api.py`
- [ ] frontend: Masters → Flat cost & parking (2 tabs), wizard price card, read-only "Edit in Flat cost", "Old price model" label
- [ ] Start fresh tool (admin, Super Admin, typed confirm, backup first) + preview purge + demo rebuild on new model
- [ ] gates + report + PRD + HANDOFF + credentials

## HOLD (root, 07:40 UTC): owner changing the money model — only 3J-A continues
- [x] 3J-A done: Masters → Flat cost & parking (2 tabs, per-sq-ft ⇄ fixed, Ready, Apply to many with preview + "N booked flats skipped", locks, permission masters.flat.edit; Sales read-only), drawer + project Pricing tab read-only with "Edit in Flat cost", guarded parking attach
- Start fresh ran on preview 07:36 UTC (before the HOLD arrived); root: keep it, do NOT restore. Backup test_database-20261121T073649Z.archive.gz + off-cluster copy.
- Demo refresh PAUSED on preview (settings key demo_refresh_pause; System Health line). Resume: POST /api/admin/demo-refresh/pause {"paused": false} once the seeder makes new-model data.
- Parked drafts (old spec): memory/qa/phase3j/story_seed_3j_draft.patch, transfer_3j_draft.patch; engine services/price_model.py + booking price path in bookings.py (committed, will be reworked for "P5 mode" + Account = Total incl. maintenance/other costs).
