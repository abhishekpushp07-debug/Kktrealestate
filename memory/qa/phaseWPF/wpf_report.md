# Phase WPF: website handler-level company filters (report)

- Branch `wpf` from main 17d6d32. Code commit 214ba2b. Tag `phase-wpf`. Not on main: it ships with R12, or as R11.1 if the owner reports more than one company on live.
- Trigger (BKA1 plan, 2026-12-13): `POST /api/flat-cost/{flat}/price` loads the flat with no company filter of its own.

## 1. Was it exploitable? (main bc7d35c, a fresh lab copy of the preview DB, private mongod 27141)
- The TS7101 Owner signs in by PIN and asks for a TS7202 flat's price (`{"p5": 0}`) — evidence/probe_main.log:
  - guard as shipped (`flats` = enforce; all 112 collections are enforced in preview): **404 "Flat not found"**;
  - lab only, `flats` switched to observe: **200 with TS7202's price** (area 1001, rate 4102, value 4,106,102).
- MC3 isolation proof (every route, TS7101 ↔ TS7202 ↔ KKT):
  - as shipped: PASS, 0 leaks (evidence/iso_enforce.md);
  - all 112 collections in observe (lab only): 72 leaks in 15 GET families, 2 cross-company PUT /flat-cost writes answered 200, 1 cache leak (evidence/iso_observe.md).
- Verdict: **not exploitable while a collection is enforced.** The handlers alone did not filter. Production's modes can't be read by us; the owner is checking Settings → System health ("N collections locked").

## 2. The fix (defense in depth: each handler filters by company itself)
- `core.company_scope.company_match(coll, cid)` returns exactly the filter enforce adds. That is `{"company_id": cid}`, or `$in [cid, None]` for audit rows of the home company, so answers under enforce stay byte-equal.
- Handlers changed:
  - flat_cost: get_cost, save_cost (PUT), price_preview (POST price): the flat loads with the company; list_costs: flats/project/parking/blocks reads.
  - bootstrap: project/block/customer summary: the project/block/customer must be the caller's company (404 otherwise) before the read model is read or rebuilt.
  - customers: panels (customer pre-check), payments (company on the query).
  - structure.tower_sales, construction.block_payment_plans (project pre-check).
  - inventory._flats (shared by both hold-register and landowner-share screens) + report_holds history/conversion counts; reports_n.hold_register hold reasons.
  - catalogues.bundle (the structured lists, e.g. users with phones); propagation_health (recent/failing audit rows).
- `/dashboard`: its cache key is already company-keyed in code (`dash:{company_id}:…`). Its "B saw A" in the observe run came from audit rows that the cross-company PUT wrote. With the PUT fixed, the observe proof shows 0 cache leaks. No change was needed.
- tools/isolation_proof.py: the write pass now refills a business 422 (`P5_MISSING` → `p5: 0`), so a price-like preview can't hide behind an empty-body 422.
  - Proof it works: on main, all-observe, the new proof finds the 4 cross-company POST price 200s that the old one missed (evidence/iso_obs_main_newproof.md).

## 3. Gates (wpf tree, ONE fresh lab copy)
| Gate | Result |
|---|---|
| Isolation proof, guard as shipped | **PASS**: 0 leaks, 0 of 1,470 id writes 2xx, 0 digests changed, 0 cache leaks (evidence/iso_enf_wpf3.md) |
| Isolation proof, **all 112 collections observe** (lab only) | **PASS**: 0 leaks, 0 2xx writes, 0 digests changed, 0 cache leaks; 476 bodies refilled (evidence/iso_obs_wpf3.md) |
| POST-price probe, TS7101 Owner → TS7202 flat | **404** under enforce and under observe (evidence/probe_enf_wpf3.log, probe_obs_wpf3.log); main under observe: 200 (probe_obs_main.log) |
| In-company A/B (main :8081 vs wpf :8082, one copy; KKT admin, TS7101 and TS7202 Owners; 138 GETs on own rows + 3 PUTs of the flat's own cost) | **PASS**: 108 byte-equal, 26 equal once clock fields are set aside, 4 equal as JSON with other key order, 3 PUT equal (evidence/ab.json) |
| A/A control (main vs main, same run) | 101 / 34 / 3 / 3. The same kinds: a read model served stored on one call and rebuilt on the other gives other key order (evidence/aa.json) |
| Targeted (wpf_company_filters, mc0, mc1, mc3, import hygiene/isolation, cm read model, phase3j ×4, phase N ×2, tower plans, hold expiry) | **130 passed**, 2 skipped |
| Full suite (sa 4×1, wpf tree) | **1,755 passed / 0 failed** (352 + 556 + 418 + 429; skipped 4 + 0 + 8 + 2) |

- Shards 3 and 4 were re-run once: the new worktree had been made without its `backend/.env` and `frontend/node_modules` links, so test_ci_build, test_publish_hold and a visit-hours 429 tripped. That was setup, not code. The links are now made by /root/ka/tools/wt_new.sh.
- One discarded run: the first enforce proof on wpf (evidence/iso_enf_wpf_contaminated.md, 10 leaks) ran on the copy that the main all-observe run had just attacked. That run left a poisoned catalogue cache entry and cross-company audit rows behind. The gates above were re-run on a fresh copy, wpf only.
- Behaviour note: an id that doesn't exist in the caller's company now answers 404 on project/block/customer summary, customer panels and payment-plans. Before, it could answer 200 with an empty or recomputed body. Real in-company ids are unchanged (A/B).

## 4. Not changed (WPF2 backlog, FORK_GUIDE)
- 623 other id loads in routers/services rely on the guard alone (sweep: evidence/sweep.json, /root/ka/tools/wpf/sweep.py). They are ranked in FORK_GUIDE: money, customer data, sign-in/access, inventory/pricing, structure/masters, files.
- Found but not in scope: `flat_cost.apply_many` loads flats by ids without a company filter (same pattern). `outbox_health` counts unpropagated audit rows platform-wide (counts only, no ids).
