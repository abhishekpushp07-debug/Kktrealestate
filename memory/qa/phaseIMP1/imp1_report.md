# Phase IMP1 — the flat-pricing import confirm reads what its preview stores

Branch `imp1` from `phase-pay1` (0a5151e), its own worktree. Tag `phase-imp1` (not merged; main frozen at 8733747).

## The bug
`POST /api/imports/flat-pricing/confirm` → 500 `KeyError: 'price'`. Preview (`_validate_flat_pricing`) stores each row as
`{flat_number, flat_id, price_paise, rate_per_sqft}`; confirm read `r["price"]`, a key preview never writes.

## Which field is right — from the code and the data
- Code: preview stores `price_paise` (paise, int; `round(price * 100)`, or rate × super built-up for rate rows). The
  manual price entry (`PATCH /flats/{id}` with `price`, routers/flats.py) turns the rupee `price` into
  `price_paise = round(price * 100)`, pops `price`, and writes a breakup line with the rupee amount. `services/validators
  .backfill_price_paise` names flats `price` as the legacy rupee float that `price_paise` replaced. Every reader uses
  `price_paise` (the portal derives a display `price` from it).
- Data (evidence/data.json, live-like preview): 322 flats, 318 with an integer `price_paise`, **0 with a `price`
  field**; 0 flat-pricing import batches waiting, 0 batch rows carrying `price`. So confirm must write `price_paise`,
  not `price`, and **no data migration is needed** (nothing was ever written with the wrong key — every confirm failed).

## The fix (routers/imports.py, 2 lines)
Confirm sets `price_paise: r["price_paise"]` and the breakup amount `r["price_paise"] / 100` (rupees, as the manual
entry and the rate-card breakups store it). Nothing else in confirm or preview changes.

## Proof — tests/test_imp1_flat_pricing.py (through the standard suite harness)
Two flats in a fresh own tower: flat A by CSV preview → confirm at ₹65,43,210.50, flat B by a manual price entry of
the same amount. Preview row `price_paise` = 654321050; confirm 200; A and B both `price_paise` 654321050 and breakup
amounts [6543210.5]; A's version +1.
- Before the fix (the same test, the fix stashed): confirm **500 INTERNAL_ERROR** (evidence/roundtrip_before_fix.txt).
- After the fix: **1 passed** (evidence/roundtrip_after_fix.txt).
Noted, not changed (outside the KeyError): the import's breakup label is "Imported price" (manual: "Manual price"), and
the import does not set `price_source` / keep the rate-card breakup the way the manual entry does. The price written is
the same.

## Full suite
Standard full suite (4 shards × 1 worker): 358 + 545 + 350 + 642 = **1,895 passed, 0 failed**, 14 skipped (PAY1's
1,894 + the new round-trip test). The worktree's `backend/.env` and `frontend/node_modules` links were checked first.

## Guard rails
Main 8733747 untouched (root's product docs only); no mobile / frontend / env / supervisor change; disk ≥ 2 GB free.
