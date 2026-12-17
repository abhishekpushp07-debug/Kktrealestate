# SEC2 — owner-app write attack matrix (12.2.0)

Fresh copy of preview (private mongod, TTL monitor off), server = the sec2 tree. Lab: `backend/tools/lab/sec2_lab.py`, runner `memory/qa/phaseSEC/lab/sec2_full.sh`; resumable per route (`/root/sec2/rows`).

**Result: PASS — 619 probes, 0 failed, 0 writes in any refusal.** Routes: 40 live write routes, 39 in OpenAPI; live-only `POST /panic` (by design, undocumented), OpenAPI-only none. Route-table guard test `tests/test_sec2_route_table.py` (a method+path served twice fails; proven with a temporary duplicate, not committed). Idle writes (excluded as infra): scope_observations:insert, scope_observations:update.

## Probes per class

| class | probes |
|---|---|
| a | 39 |
| b | 39 |
| c1 | 39 |
| c2 | 39 |
| d1 | 39 |
| d2 | 39 |
| e | 13 |
| f | 13 |
| g | 13 |
| h | 13 |
| i | 28 |
| j | 28 |
| k1 | 40 |
| k2 | 32 |
| l | 31 |
| m | 32 |
| n | 40 |
| o | 37 |
| p | 28 |
| q | 37 |

Classes not applying to a route: 180, each with its reason in `matrix.json` → `na`.

## Runs
- Pass 1 (full17, 13:07): 626 probes, 35 failed → all classified (none an app hole):
  1. **o (rate), 25** — harness: the per-minute bucket rolled over mid-class (first 12 were 429). Fix: refill at a fresh minute before each probe when needed. **Re-measured for every applicable route: 37/37 → 429.**
  2. **p, 5** — customers are company-wide (website create/update_customer check the company, not a project) → p N/A on `/sales/customers` routes; `flats/undo` → 410 (the undo token is looked up by the person's own id; any other token is the website's 410).
  3. **q ×3, m ×1** on `kyc/uploads/{upload_id}` → 404: `_upload()` checks the upload is the person's own first (website's 404 before rights/body), 0 writes.
  4. **b ×1**: refresh_tokens deletes in the window = Mongo's TTL monitor (TTL index, db.py:109), not the request → the copy's TTL monitor is off for the matrix (no blanket write-ignore).
- Accepted extra refusal statuses (ALSO table, reason recorded on the row): q/m 404 on kyc uploads/{upload_id}; p 410 on flats/undo.
- Pass 2 (full18, 13:34): the 9 routes with a non-o failure re-measured on a new fresh copy + the lock/rate/control tail (always re-runs); the other 31 routes kept their pass-1 rows (they passed with the TTL monitor on, i.e. stricter). Root ruling: partial re-run accepted, class o re-measured for every route.

## Declared deviation (website parity)
- A one-project person may create/edit customers in the app: customers are company-wide on the website too. Backlog (launch track, WPF2/SaaS): review whether customer create/edit should follow project scope. No change now.

## Controls that did not succeed (the valid request itself)

| status | code | route |
|---|---|---|
| 422 | VALIDATION_ERROR | `/sales/bookings/{booking_id}/agreement-signed` |
| 409 | NOT_SIGNED | `/sales/bookings/{booking_id}/agreement-signed/correct` |
| 409 | ALREADY_DEMANDED | `/sales/bookings/{booking_id}/other-charges/demand` |
| 409 | HANDOVER_BLOCKED | `/sales/bookings/{booking_id}/complete` |
| 401 | PIN_REQUIRED | `/sales/payments/{payment_id}/clear` |
| 401 | PIN_REQUIRED | `/sales/payments/{payment_id}/bounce` |
| 401 | PIN_REQUIRED | `/sales/payments/{payment_id}/reverse` |
| 422 | VALIDATION_ERROR | `/sales/customers/{customer_id}/kyc/upload-url` |
| 404 | NOT_FOUND | `/sales/customers/{customer_id}/kyc/uploads/{upload_id}/confirm` |
| 422 | VALIDATION_ERROR | `/sales/customers/{customer_id}/kyc/uploads` |
| 404 | NOT_FOUND | `/sales/customers/{customer_id}/kyc/uploads/{upload_id}/parts/{n}` |
| 404 | NOT_FOUND | `/sales/customers/{customer_id}/kyc/uploads/{upload_id}/complete` |
| 422 | P5_MISSING | `/sales/flats/{flat_id}/price` |

Each refusal class is judged on its own expected status (e.g. a → 401 device, p → 404 scope, q → 403 right), so a recipe that would be refused for another reason doesn't pass a class by accident. Still, these controls aren't a green proof that the recipe is a valid write; they're listed for root's ruling.
