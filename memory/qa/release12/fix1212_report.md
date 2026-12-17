# 12.1.2 pocket: TRF1 + AGR1 + AT3 (branch `fix1212`, from `phase-release-12.1.1`)

Labs: each on its own fresh copy of the preview (private mongod, port 27141; nothing written to the preview).
Before = 12.1.1 code (`/app`, served from the same fresh copy), after = `fix1212`. Evidence: `evidence_1212/`.
Tools: `backend/tools/lab/trf1_lab.py` (run / lock / actions / cmp), `trf1_mismatch_count.py`,
`memory/qa/release12/lab/trf1_run.sh`, `trf1_fin.sh`; `bka3a_srv.sh copy` now fails loudly on a broken dump.

## TRF1: the booking's flat display follows a transfer / swap

**Website-only proof (12.1.1).** 12 website transfers + 12 website swaps (owner token) on a fresh copy: every move
succeeded and the flats/bills moved, but **36 of 36 moved bookings** still showed the old flat number
(`flat_snapshot.flat_number` ≠ the flat they hold). So the root is the website handler, not the app.

**Fix (`routers/bookings.py`).** `_flat_display(flat)` → `$set` of `flat_snapshot.flat_number`, `flat_type_code`,
`flat_type_id`, `saleable_sqft`, `super_builtup_sqft`, `floor` from the new flat:
- transfer: in the same `$set` as the move;
- swap: in each booking's own `guarded_update`, inside the existing one-transaction swap (all-or-nothing).
- Price fields of the snapshot (`price`, `price_paise`, `price_breakup`) are untouched: the booked price stays history.
  No block/tower identifier lives in the snapshot (the booking's own `block_id`/`block_name` already move).

| Check | Result |
|---|---|
| Website after the fix: same 12 + 12 | **0** stale of 36 |
| Twins 12.1.1 vs fix (`cmp_run.json`) | 24 compared, **24 differ only on the display fields**, 0 other |
| Lock mid-swap (`after/lock.json`) | 10 swaps staggered 0.15 s across the lock (lock applied 0.30→0.80 s; 3 swaps in flight during it): **6 whole** (both bookings moved, both shown right), **4 none** (409 LOCKED, nothing moved), **0 partial**. Same run on 12.1.1: 6 "partial" = the stale display itself |
| FIN + Universal 41 laws | W (12.1.1) 41/41, A (fix) 41/41, C (12.1.1 control) 41/41; control 0 differences |
| FIN W vs A | every difference is a flat label (e.g. dues-list `flat: V4 → V3`) or a row moving with it; with labels masked and lists compared as multisets (`fin/fin_keyed.py`): **0 of 396 responses differ** — no money figure changed |
| Targeted `tests/test_trf1_agr1.py` | 3 fail on 12.1.1, 3 pass on fix |

**Every `flat_snapshot` reader (`readers.txt`, 43 files):** all read the display fields only (flat number, type,
sqft, floor) — booking list/detail/search, customers, CRM, family, portal, Home cards, demand register, events,
reports (v3, powerful, FIN-1/3/4/5, CUS, SAL, PRJ, dues list), reminders, includes, agreement desk, PDFs → after a
move they show the flat the buyer holds. Three read the price: `services/discount.py`, `tools/backfill_discount.py`
and `bookings.py` (`_transfer_price`) → unchanged, still the booked price. PDFs (receipts, demand letters,
statements, cost sheet, allotment) are built on each download, so a re-download names the current flat; stored
docgen documents (`generated_documents`) keep the text they were made with.

**Preview mismatch count (read-only, `preview_mismatch.json`, no repair):** 152 bookings that a flat points to;
**6 show a different flat** (all Shree Ganesh Heights; flat_number 5, floor 4, type 4, saleable sqft 5);
0 bookings whose `flat_id` disagrees with the flat. Repairing those 6 needs your ruling.

## AGR1: agreement-signed action on p5_first bookings

Confirmed: on `p5_first` the old route hands off to the Agreement desk save without a copy, which always answers
422 ("Upload the signed agreement copy…"). `booking_actions.agreement_signed` now gives
**"Mark the agreement done on the Agreement desk, with the signed copy"** for an active, not-marked `p5_first`
booking (`services/booking_rules.py`). `correct_signed` is unchanged: once the desk marks it, the correction route
works on `p5_first`. Twins (`cmp_actions.json`): 95 bookings, 89 identical, **6 differ only on `agreement_signed`,
all p5_first**, 0 other.

## AT3: `/me` gains `user_id`

`GET /owner-app/v1/me` adds `user_id` (the person's own user id), nothing else; docs/contract regenerated
(`owner_app_docs --check`: docs match the code). **`--p28b` not made:** the website only creates a non-`p5_first`
booking after a project's billing rule is changed (`PATCH` project `billing_rule`), which changes every new booking
of that project on the preview; I did not do that. JRN-1103 rests on the L1 lab twins (legacy agreement-signed on
non-p5_first bookings), unless you want the project-rule flip.

## Suite (fix1212, 4 shards × 1)
539 passed · 438 passed, 7 skipped, **1 failed** · 626 passed · 465 passed, 7 skipped.
The failure: `test_phase_b_hardening_review.py::test_receipt_pdf_text_and_deterministic` (two downloads of a
receipt 1 s apart differed). Never seen in earlier suites; not a FLK1 test. Re-runs: that shard's 73 files twice on
fix1212 → 439 passed both; the file alone 3× on fix1212 and 3× on 12.1.1 → 20 passed each. No transfer/swap in that
test. Treated as a new flake; the release suite on main is the gate.
