# Phase BKA3a (MASTER_PLAN P08): customers on the owner-app API + the writer lane

- Branch `bka3a` from phase-bka1b (0d19840). Code 987a9d1. Tag `phase-bka3a`. Backend only; ships with R12.
- Lab: a private copy of the preview DB (mongod 27141) and a lab backend with **fake storage only** (fake Supabase 8196, fake object storage 8195; the real Supabase / Emergent storage keys blanked; evidence/bka3a_srv.sh.txt). Two modes: `routed` (Supabase routed → signed / TUS path) and `server` (Supabase off → the website's server path).

## What was built
- `routers/owner_app_customers.py`, the website handlers in-process with web_user (BKA D1):
  - reads (reader lane): `GET /sales/customers?q=` → customers.list_customers, `GET …/check-duplicate`, `GET …/{id}` (never revealed);
  - writes (writer lane): `POST /sales/customers` → create_customer (CustomerIn, gapless.CUSTOMER), `PATCH …/{id}` → update_customer (CustomerUpdate, version / If-Match);
  - KYC, both website paths, picked as the website picks them (media.sign answers mode "server" when Supabase is not routed): `kyc/upload-url` → media.sign, `kyc/uploads/{id}/confirm` → media.confirm; `kyc/uploads` → files.upload_init, `…/parts/{n}` → files.upload_part, `…/complete` → files.upload_complete. The co-applicant must be this customer's, and the upload must be this person's own KYC upload for this customer. Otherwise the website's own rules apply (files.check_init: sales.customer.edit, 10 MB, PDF/JPG/PNG/HEIC).
- `routers/owner_app_writer.py`, the generic writer lane:
  - `writer`: device + fresh rights (`_check` again, never the 30 s auth cache) + 30 writes/min per link (429 SLOW_DOWN + Retry-After);
  - `run()`: a required Idempotency-Key, then the lock check right before the write (409 LOCKED), a per-process write gate (OWNER_APP_MAX_WRITES, default 2), and `utils.VIA = "owner_app"`;
  - the store is `owner_app_idempotency` (company + link + key unique, TTL 24 h, company guard). What is kept follows the orchestrator's table (README §16): 2xx, 400/410/413/415/422, and 409 DUPLICATE_PHONE / DUPLICATE_PAN / VERSION_CONFLICT. Never kept: 401/403/404/423/429/5xx and any other 409. The body is checked with the website's own model inside `run()`, so a 422 is an answer the key keeps.
- `utils.write_audit`: on the app lane only, `after.via = "owner_app"`, replacing a handler's own via (test). The website's calls are unchanged.
- **Finding, fixed:** the website's `IdempotencyMiddleware` (Phase K) took every `POST /api/*` with an Idempotency-Key, owner-app paths included. It stored every answer below 500, so a 429 was replayed for the rest of a lab run, and it keyed app claims by client IP. `/api/owner-app/` is now exempt (one line + test). The writer lane's store is the only one for app writes. The website side is backlog IDEM1 (FORK_GUIDE).
- Codes from the website's registry (errors.py, found by the full suite's registry gate): no key → **428** IDEMPOTENCY_KEY_REQUIRED (as the website's payments; the plan said 422), a send still in progress → 409 **IDEMPOTENCY_IN_PROGRESS**.
- Docs: README §15 (customers) + §16 (writer lane, the store table), contract.json, openapi, index snapshot, permission matrix, data map.

## Proof (lab copy, evidence/)
- **Reads (JRN-885/886 + get)**, for owner, sales and accounts: search pages 1–2 (name parts, phone parts, a code, a full name, none), check-duplicate (hit, excluded, miss) and opens. **216 comparisons, 0 differences** (36 result rows in the final run, 621 in the run before; the picks are random).
- **Q-1457, Must 0 / Plan 0: 0.**
  - Inputs: 50 varied inputs (co-applicants 0–3 with phones/PAN/Aadhaar, PAN, Aadhaar, bank, nominee, addresses, permanent = current, dob, email, consent, tags, channel, language…). Each was created and then edited once on the website and once on the app (10 as Sales).
  - Compared: the saved customer (every `*_enc` decrypted, pan_hash checked against the PAN), the API answers and every audit row.
  - Twins differ only in phone / PAN / Aadhaar (unique rules; masks equal by construction) and in the app's `via`. On update rows the via also appears in `changed_fields` ("Via → owner_app", the visible tag in History).
  - KYC (JRN-889): 6 twins / 12 files per mode, **0 differences** in both `routed` and `server`. Compared: the files rows, the answers, the kyc.upload rows and the customer GET after KYC. **0 plain PAN** in the stored customers.
- **Q-1458, Must 0: 0.** 200 sends over 20 keys (10 one by one, 10 as bursts of 10 concurrent) → 1 customer per key, 0 extra, all 200 answers 201 (the replays are the stored first answer).
- **JRN-888:** no key → 428 IDEMPOTENCY_KEY_REQUIRED; another body under the same key → 422 IDEMPOTENCY_MISMATCH; nothing written. **JRN-890:** accounts → the website's own 403 PERMISSION_DENIED (same detail), nothing written. Business refusals match the website: 409 DUPLICATE_PHONE and 422 VALIDATION_ERROR (same detail / errors).
- **Q-1459, Must 0: 0 gaps.** 121 numbers in the core run (final code, re-run after the registry codes) (website and app creates, with duplicate / validation / no-right / mismatch failures mixed in) and 30 in limits: unique and contiguous.
- **JRN-892:** 30 × 201, then the 31st → 429 SLOW_DOWN, Retry-After 49. **JRN-891:** locked → 409 LOCKED, 0 written.
- In every run: 0 website idempotency claims on app paths.
- **Q-1460 (website p95, the Q-252 method)**, at the orchestrator's mix: 10 phones at 60 calls/min, 2 % creates (~12 a minute in total), the rest search / check-duplicate / open. The website-only control runs at the same mix in each trial; the rule is app ≤ control + 5 points.

| Trial | App | Control | App − control |
|---|---|---|---|
| 1 | +12.9 % | +10.3 % | 2.6 |
| 2 | +9.4 % | +5.5 % | 3.9 |
| 3 | +5.1 % | +0.1 % | 5.0 |
| 4 | +10.6 % | +9.1 % | 1.5 |
| **Median** | **+10.0 %** | +7.3 % | 3.25 |

  - **Must ≤ 15 % met (median +10.0 %).** Plan ≤ 10 % is met only at its edge (two of four trials over). The lane check (≤ control + 5) holds in every trial; trial 3 is at the edge.
  - All app calls answered 200/201.
- **WB1 (S1 finding, orchestrator):** at 20 % creates (~120 a minute), app +20.9 % / control +12.5 % (run 1, whose control lost creates to a duplicate-phone bug in the tool), then **app +750 % / control +670 %** (run 2, 307 / 277 creates). Write bursts move the shared data stamp, so the report screens recompute. It is the cost of website writes, not of the app lane.
- **Full suite** (standard: sa, 4 shards × 1 worker, final code): 571; 449 / 8 skipped; 429 / 2 skipped; 355 / 4 skipped → **1,804 passed, 0 failed**. (The first run found 3 gate failures, all fixed: the lab-DB bind guard, the error registry → 428 / IDEMPOTENCY_IN_PROGRESS, and bugbear B023 in the lab.)
- Tests: tests/test_bka3a_customers.py (routes need a phone, openapi, the store table, the website model, replay / key order / mismatch / transient / 5xx / lock / 20 concurrent, the via rule, the middleware exemption). Targeted set: 179 passed.

## Known, for later pockets
- A server stopping mid-write leaves that key at 409 IDEMPOTENCY_IN_PROGRESS until its 24 h end (never written twice; README §16).
- BKA5a must wrap the website's payment idempotency deliberately (the middleware no longer covers app paths).
