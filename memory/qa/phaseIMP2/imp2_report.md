# Phase IMP2 — an imported flat price behaves like a manual one (REQ-1580/1581, Q-1530)

Branch `imp2` from `phase-ob2` (20d9512). Tag `phase-imp2` (not merged; main frozen at 8733747).

## Step 1 — measure (evidence/q1530_before_fix.json)
Two identical fresh live-like copies, the same 10 Available flats (busiest project, ids equal on both):
- copy I: CSV import at P1 (price + ₹12,345.67), then manual P2 (P1 + ₹50,000), then manual P1 again;
- copy M: manual P1, P2, P1.
After each step I read six things: the flat doc, `GET /flats/{id}`, the price screen `GET /flats/{id}/pricing`, the
booking price card (`POST /bookings/breakdown-preview`, BKA3c path), `POST /flat-cost/{id}/price`, and the owner-app
cost sheet. That is 180 comparisons.

**Result: 90 differences, at every step, on the flat doc, the flat and the price screen.** The import:
- left `price_source` as it was ("rate") where the manual entry writes "manual";
- labelled the breakup "Imported price";
- kept no rate-card price or breakup (`rate_card_price_paise` / `rate_card_breakup` missing where manual keeps
  ₹48,03,800 and "Rate ₹4575/sq ft × 1050 sq ft");
- wiped `rate_per_sqft` (4575 → None) and unlinked `rate_card_id`.

The price screen shows these figures, so a user sees the difference. After a later manual change and a re-entry the
import-first flat kept the "Imported price" price as its rate-card price and restored "Imported price" with
`price_source: rate_card`.

The other three readers did not differ. The booking price card answered 200 with the same figures. The flat-cost price
and the app cost sheet answered 409 the same way on both copies, because these flats are not priced from a flat cost.

Existing flats priced by import on the live-like copy: **0** (no "Imported price" breakup; every confirm failed before
IMP1). Nothing to migrate.

## Step 2 — fix (difference proven)
- `routers/flats.py`: the bare-`price` branch of the manual price entry (the manual / revert-to-rate-card flow) moved
  unchanged into `manual_price_changes(before, price)`, and `update_flat` calls it.
- `routers/imports.py`: for a **price** row the confirm now sets exactly what that function returns for the flat as it
  is. That is `price_source: "manual"`, the value the website's own manual entry writes for a directly entered price
  (flats.py), plus the "Manual price" breakup and, on a first override, the kept rate-card price and breakup.
  `rate_per_sqft` and `rate_card_id` are no longer wiped. `price_paise` is the same as before (REQ-1581: 481614567,
  505234567, … equal before / after).
- **Rate rows** (`rate_per_sqft` given) are unchanged: they still write rate, price and the "Imported price" label.
  Nothing reads that label; the only label any code branches on is "Manual price" (flats.py). They were outside the
  measured sequence.

## Proof
- **Q-1530, after the fix** (evidence/q1530_after_fix.json): 180 comparisons, **0 differences**. **PASS.**
- **tests/test_imp2_import_like_manual.py:** two twin own-tower flats, one import-first and one manual-first, compared
  on the price screen fields after each of the three steps. Before the fix it fails at step 1
  (evidence/test_before_fix.txt); after the fix it passes, with IMP1's round-trip test (evidence/test_after_fix.txt).

## Full suite
Standard full suite (4 shards × 1 worker): 646 + 402 + 507 + 359 = **1,914 passed, 0 failed**, 14 skipped (WPF2a's
1,909 + OB2's 4 + this pocket's 1).

## Guard rails
- Main 8733747 untouched (root's product docs only).
- No mobile, frontend, env or supervisor change.
- No migration.
- Lab copies dropped.
- `.env` links checked.
- Disk ≥ 2 GB free.
