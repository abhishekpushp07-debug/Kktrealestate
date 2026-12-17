# SEC2 — owner-app write attack matrix (12.2.0)

Fresh copy of preview (private mongod, TTL monitor off), server = the sec2 tree. Lab: `backend/tools/lab/sec2_lab.py`, runner `memory/qa/phaseSEC/lab/sec2_full.sh`; resumable per route (`/root/sec2/rows`).

**Result: PASS — 637 probes, 0 failed; every one of the 37 controls is a valid write (200/201/202); no write in any refusal (the 2 class-m rows that write are accepted requests whose unknown field was dropped: sentinel_stored false).** Routes: 40 live write routes, 39 in OpenAPI; live-only `POST /panic` (by design, undocumented), OpenAPI-only none. Route-table guard test `tests/test_sec2_route_table.py`. Idle writes (excluded as infra): scope_observations:insert, scope_observations:update. Final server = the 12.2.0 candidate (with UPL1).

## Probes per class

| class | probes |
|---|---|
| a | 39 |
| b | 39 |
| c1 | 39 |
| c2 | 39 |
| d1 | 39 |
| d2 | 39 |
| e | 16 |
| f | 16 |
| g | 16 |
| h | 16 |
| i | 31 |
| j | 31 |
| k1 | 40 |
| k2 | 32 |
| l | 31 |
| m | 32 |
| n | 40 |
| o | 37 |
| p | 28 |
| q | 37 |

## Runs
- Pass 1 (full17, 13:07): 626 probes, 35 failed → all classified (none an app hole):
  1. **o (rate), 25** — harness: the per-minute bucket rolled over mid-class (first 12 were 429). Fix: refill at a fresh minute before each probe when needed. **Re-measured for every applicable route: 37/37 → 429.**
  2. **p, 5** — customers are company-wide (website create/update_customer check the company, not a project) → p N/A on `/sales/customers` routes; `flats/undo` → 410 (the undo token is looked up by the person's own id; any other token is the website's 410).
  3. **q ×3, m ×1** on `kyc/uploads/{upload_id}` → 404: `_upload()` checks the upload is the person's own first (website's 404 before rights/body), 0 writes.
  4. **b ×1**: refresh_tokens deletes in the window = Mongo's TTL monitor (TTL index, db.py:109), not the request → the copy's TTL monitor is off for the matrix (no blanket write-ignore).
- Accepted extra refusal statuses (ALSO table, reason recorded on the row): q/m 404 on kyc uploads/{upload_id}; p 410 on flats/undo.
- Pass 2 (full18, 13:34): the 9 routes with a non-o failure re-measured on a new fresh copy + the lock/rate/control tail (always re-runs); the other 31 routes kept their pass-1 rows (they passed with the TTL monitor on, i.e. stricter). Root ruling: partial re-run accepted, class o re-measured for every route.

- Pass 3 (full19 → full21, root ruling (a)): every control must be a valid write on the website's own terms. The 13 routes whose control had failed were re-measured with fixed recipes: agreement-signed on a non-p5_first booking (project billing rule set to proportional on the website for that booking, then put back), correct after signing, other-charges demand on bkal1's "Lab: all on the last stage" plan line, complete on a done tower (bkal3 done_tower) with every due paid (paid_up), KYC with a co-applicant and real PDF bytes through each flow, flats/price with P5 typed, payments clear/bounce/reverse with the PIN stamp.
- Route table: stamp/idem are now read from the handler plus the same-module helpers it calls. clear/bounce/reverse (via `_cheque`) are idempotent + PIN, so they now get classes e–j: 18 rows, all pass. The contract was right; its wording now says "else 401 PIN_REQUIRED" for these three, like payment_record (owner_app_docs, docs-only).
- **Finding → UPL1 (fixed in 12.2.0):** the app KYC part route got the 2 MB early cap instead of the 5 MB part limit (infra matched only the website path), so every app KYC photo over 2 MB failed with 413. Now exact-path matched. The parts route's k1/k2 probe the real limit (5 MB + 2 KB): 413 at the cap and 413 FILE_TOO_LARGE at the route.
- Lab-only fixes along the way: the flat pool refills from cancelled probes when it runs dry; setup writes and controls wait out a 429 (probes never do).
## Declared deviation (website parity)
- A one-project person may create/edit customers in the app: customers are company-wide on the website too. Backlog (launch track, WPF2/SaaS): review whether customer create/edit should follow project scope. No change now.

## Controls

All 37 succeed: {200: 28, 201: 8, 202: 1}.
