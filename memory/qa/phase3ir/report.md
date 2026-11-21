# Phase 3IR — Independent review fixes · report (2026-11-21)

Scores before: architecture review **88 / 100** (ARC-01…05), database review **82 / 100** (DB-01…05), tester iteration 18
(2 bugs). Final code: backend tree **8bd4da2 (commit f9f77cd)**. Owner money rules, figures and on-screen wording unchanged.

## 1 · Finding → fix → test → evidence

| Finding | Fix | Test (fails before / passes after) | Evidence |
|---|---|---|---|
| Tester: preflight (OPTIONS) from a foreign origin still carried `Access-Control-Allow-Methods / Max-Age / Allow-Credentials` (REQ-425) | `DenyByDefaultCORS.preflight_response`: foreign origin → plain 400, no `Access-Control-*` header | `test_phase3ir::test_preflight_from_foreign_origin_has_no_cors_header_at_all` | preview: `OPTIONS /api/health` Origin evil.example → 400, 0 CORS headers |
| Tester: `/api/health` had no pool info (REQ-426) | `db_pool: {max, min}` (no URL / secrets) | `test_health_shows_pool_max_min_without_secrets` | preview: `{"max": 40, "min": 2}` |
| ARC-01: one 2 s detection attempt; a slow start pinned the process to ordered writes for its life (REQ-427/428) | `uow.detect_transaction_support()` → bool; on failure `detect_until_confirmed()` retries with backoff 1 → 60 s; mode reads **"not confirmed yet"** until the DB answers (writes stay ordered + compensation meanwhile — always safe). `KKT_EXPECT_TRANSACTIONS=1` (set it on **live**, off on preview): `/api/ready` is 503 until the process runs in transaction mode. System Health: "Transaction mode: …" | `test_transaction_detection_retries_until_confirmed`, `test_expected_transaction_mode_gates_readiness` | health / ops `transaction_mode` |
| ARC-03: the shared Redis day count was flushed once a minute per process → overshoot (REQ-429) | budget **reserved before use**: each process `$inc`s a block of cap/400 in `redis_usage` before spending it; over the cap → Redis off for the day | `test_redis_budget_is_reserved_before_use_across_processes` (4 processes: used within ±1 % of the cap) | |
| ARC-04: `usePrefetch` keyed without the user id (dead code) (REQ-430) | removed | ESLint / build | `yarn lint` clean |
| ARC-05: booking lease (30 s) never renewed (REQ-431) | a renewal task extends the holder's lease every half lease; each renewal is logged and counted; System Health "Booking lease renewed N times" | `test_long_money_operation_renews_its_booking_lease` | |
| ARC-02 (part): a result too large for the shared cache was dropped silently (Redis > 900 KB, Mongo > 15 MB, process cache > ¼ budget) (REQ-432) | recorded per report family (`cache.TOO_LARGE`), logged once, System Health "Report too large to keep ready: …" | `test_result_too_large_for_shared_cache_is_recorded`, `test_process_cache_records_a_result_too_large_to_keep` | none today on preview |
| DB-01: strict prefix-duplicate indexes (REQ-433) | dropped through code (`db.REDUNDANT_INDEXES`, never re-created): `audit_logs.entity_type_1_entity_id_1` (⊂ `audit_entity_created`, 4 accesses), `customers.company_id_1_full_name_1` (⊂ `ks_company_full_name_id`, 0), `login_events.email_1` (⊂ `email_1_ip_1_success_1_created_at_-1`, 0). Prefix duplicates that **are** used (`bookings.project_id_1_status_1` 13,555 ops, `bookings.customer_id_1` 17,505, `leads.company_id_1_status_1` 604, `customers.company_id_1_phone_1` 225, `bookings.search_booking_number` 1,389) are kept. 0-access indexes kept and listed on System Health (43 on preview) | `test_redundant_prefix_indexes_are_not_in_the_index_set` + `test_index_snapshot` (244 indexes) | `docs/index_snapshot.json` |
| DB-03: Hold without expiry possible through raw writes (REQ-434) | DB validator (`$expr`): `status = Hold` ⇒ `hold.expires_at` is a string (service layer already 422s a missing / past expiry); System Health "Holds without a future expiry: …" | `test_hold_without_expiry_is_refused_by_the_database` | preview 0, medium 0; **kkt_volume 4** (legacy rows, listed, not invented) |
| DB-04: backups only inside the cluster (REQ-435) | nightly BACKUP streams the archive to Emergent Object Storage (`kkt-erp/backups/<archive>`), records size / sha256 / money tie-outs; `tools/offsite_drill.py` downloads it, checks sha256, restores onto scratch `kkt_offsite_drill`, compares tie-outs, drops the scratch DB; System Health "Off-cluster backup: <time> · <MB>" | drill exit 0 | **preview copy 91.1 MB at 02:00 UTC; drill: sha256 ok, 0 differences** (82 bookings, 1,675 payments ₹37,52,05,291, 600 demands, 3,026 ledger rows, 6 waivers, 186 flats) — `phase3ir_offsite_*.log` |
| DB-04: audit_logs 470k rows for 82 bookings (REQ-436) | explained, nothing deleted (owner rule): 186,085 of 187,768 `payment.post` rows belong to payments that no longer exist — the **nightly demo refresh** re-creates the story every night through the API (`python-httpx`, 2025-04 → today) and the history of each run is kept; daily growth now ~1–4k rows. `document.generated` 74,955 = one row per document + one booking-timeline row (shown in booking history — not noise). No duplicate technical write found, so no write was stopped | breakdown query in this report | top actions: payment.post 187,768 · document.generated 74,955 · demand.create 46,542 · lead.create 14,285 · customer.create 14,263 |
| DB-05: demand seq guard int only; ledger metadata drift (REQ-437) | unique partial filter `installment_seq: {$type: ["int","long"]}` (old index replaced once); `validate` on `ledger_entries` after each successful demo refresh | `test_demand_sequence_guard_covers_long` | |
| **Found by the 3IR preview tie-out gate** (218/219): "ledger share state today == booking summary (as-of path)" failed for 2 preview bookings (BK-2526-3664: as-of ₹-7,031 other-charge due vs summary ₹22,969; BK-2526-3640). Cause: the tester's run at 01:33 UTC posted and **reversed** receipts; `shares_as_of` zeroed the other-charge step of every `REVERSAL` row, so a reversed other-charge receipt still counted as paid in the as-of path (booking summary, the owner's figure, was right) | `definitions.shares_as_of`: a `REVERSAL` row keeps its running other-charge step (a flat-value reversal leaves that running value unchanged, so it still steps 0) | `test_as_of_share_state_counts_a_reversed_other_charge_receipt` (before: 300 ≠ 500) | preview diagnostic after the fix: 0 bookings differ |
| Suite order race (RS chunk 13): `test_payment_allocation_flag_and_agreement_signed` took the newest active booking, which `test_phase3e_entry` had just signed → 409 ALREADY_SIGNED | test picks an active booking not yet signed (assertions unchanged) | itself | |
| Create booking p95 > 259 in one 3I Redis run (REQ-438) | cause: the `bk_dues` span (catch-up demands for stages already complete, one numbering round-trip per installment) has the widest tail — p50 61 / p95 113 ms of a 128 / 182 ms total; the run-to-run spread follows which flats the run books. **The two 3I "Redis repeats" (198.6 / 185.2) ran without Redis** (the repeat script did not set `LD_LIBRARY_PATH`, so `redis-server` never started) — the 3IR gate checks `redis-cli ping` before every Redis run | spans: `phase3ir_cb_*.log` | §2 |

## 2 · Gates on the final tree

App code changed in 3IR, so **no 3I chunk was reused**. Suites ran on backend tree `bfa00b9` (RS) / `8bd4da2` (SA); the
only change between them is the test file `tests/test_phase_s1_templates.py` (order-race fix), and the one RS chunk holding
it (chunk 13, 48 tests) was re-run on `8bd4da2` — every other RS chunk is kept under the reuse rule (no file it runs changed).

| Gate | Result |
|---|---|
| Full suite, standalone | **999 collected · 993 passed · 6 skipped · 0 failed** (tree 8bd4da2) |
| Full suite, replica set (`KKT_TXN_STRICT=1`) | **999 collected · 995 passed · 4 skipped · 0 failed** (951 on bfa00b9 + chunk 13 = 48 on 8bd4da2) |
| Test-id parity | **identical, 999 ids in both modes**; only outcome difference: `test_bill_write_in_transaction_keeps_money_rev_consistent[True/False]` skip on standalone (needs transactions) — by design |
| Equivalence (3I final `beedd72` vs 3IR) | kkt_medium / kkt_volume / test_database: **438 vs 438 requests · 0 differences** each |
| Tie-outs | preview tieout + **219/219** report tie-outs, as-of replay, exports: exit 0 (first gate run on the pre-fix tree: 218/219 → the as-of finding above); kkt_medium and kkt_volume: tieout, report tie-outs, as-of replay, exports all exit 0 |
| Elite perf, 3 runs without Redis | 18/18 surfaces within budget each; **Create booking p95 208.0 / 194.3 / 205.0 ms** |
| Elite perf, 3 runs with Redis (ping checked first) | 18/18 within each; **Create booking p95 196.8 / 194.2 / 196.9 ms** (≤ 259 in all six) |
| Reports v3 (no Redis / Redis) | 50/50 and 50/50 within budget |
| Drills (races, stale, engagement × standalone / RS × no Redis / Redis) | 12/12 exit 0 |
| Off-cluster backup + scratch restore drill | copy 91.1 MB, sha256 ok, tie-outs **0 differences** |
| ESLint / build | `yarn lint` clean; production build initial JS 112.7 KB gzip (≤ 250 KB) |
| Preview OpenAPI | 200, 634,016 B |

Note on the perf gates: they ran before the one-line as-of fix (`definitions.shares_as_of`), which is not on the
create-booking path; the report gates after it (preview / medium / volume tie-outs, equivalence, drills) all re-ran.

## 3 · Scale plan for ARC-02 (later, not tonight)

The report engine loads per-company rows and filters / groups / pages in Python. Fine at 1,500 bookings (50/50 ≤ 300 ms);
at ~10× the heaviest providers grow linearly. Push into the aggregation pipeline, in this order:
1. **Bills raised / Demand register** (`reports_v3/fast.py`): `$match` + `$group` by booking / stage + `$facet` page — est. 60–70 % less transfer and Python time at 15k bookings.
2. **Customer status / Outstanding** (`reports_v3/customers.py`, `customers2.py`): page in Mongo on the kept money snapshot (`money_snapshots`), sort key indexed — est. 3–5× at 15k.
3. **Collections / Bank-wise**: `$group` by day / mode / bank server-side — est. 2–3×.
4. Keep the one-engine contract: providers return rows already filtered and paged; the engine keeps formatting, totals rows and exports.

## 4 · Open (honest)

- **CORS on the preview URL**: the app now answers a foreign-origin preflight with a bare 400 (verified on `localhost:8001`,
  test passes). Through the preview URL the request never reaches the app — the platform edge (Cloudflare) answers 204 and
  adds `access-control-allow-origin: *` to every response, foreign origin or not. That is the preview platform, outside the
  code; the live ingress must be checked to pass OPTIONS through to the app (not verified here — production is never touched).
- `kkt_volume`: 4 legacy Holds without a future expiry and 22 bills dated before their booking (created 2026-11-17 by an
  older tool; today's seeders cannot produce either). Listed by System Health / integrity on that test dataset; not edited.
- Redis gate runs: 41–43 Redis commands per perf run (the per-process cache answers repeats) — Redis is up and used, but
  its effect on these gates is small.
- ARC-02 full fix (aggregation-side reports) is planned in §3, not built.

## 5 · Follow-up after tester iteration 19

- **Stale served bundle (HIGH):** preview serves the static production build (`PREVIEW_MODE=production`); it was last built 2026-11-20 17:08 UTC, so the 3IR System Health lines were not live. Rebuilt with `yarn preview:build` → `main.f9b8052a.js` (2026-11-21 07:12 UTC); the served index references it and the served chunk `9325.e209848d.chunk.js` contains the new System Health ids.
- **New standing gate:** after any frontend change run `yarn preview:build`, then `bash memory/qa/check_served_bundle.sh`. It exits 1 if the build is older than the newest file in `frontend/src`/`public`, or if the bundle preview serves differs from `build/`.
- **System Health polish:** the unused-index line is now a collapsible list, one row per index with name, access count and since (51 on preview; the counters count from the last mongod start). "Report too large to keep ready" and "Booking lease renewed" are always shown ("none" / "0 times"). Prettier, ESLint, format and guard-scan tests are clean; checked by screenshot on preview.
