# Phase BKA3a (MASTER_PLAN P08): customers on the owner-app API (search, duplicate check, create, edit, KYC)

- Phase version: phase-bka3a. Builder: web_app_dev, branch `bka3a`. Backend only.
- Read first: phaseBKA/discovery.md, phaseBKA/contract_design.md (D1 reuse, D3 writer lane + idempotency, D5 errors).
- Customers are CRM, not masters, so they're in scope for the app booking flow (wizard step "Who").

## Decisions
- Read routes (reader lane), wrapping the website handlers in-process:
  - `GET /sales/customers?q=` (search name/phone/number, scoped as the website);
  - `GET /sales/customers/check-duplicate` (the website's rule and response);
  - `GET /sales/customers/{id}` (the fields the wizard needs, the same masking as the website for this person).
- Write routes (the **writer** lane from contract_design D3, built here for the first time):
  - `POST /sales/customers`: the website's create (`sales.customer.create`), with the same body model (incl. co-applicants and KYC fields), the same validations, and gap-free customer numbers (BK3).
  - `PATCH /sales/customers/{id}`: the website's editable fields and rights only.
  - KYC: `POST /sales/customers/{id}/kyc/upload-url`, then the confirm/attach, reusing the website's media/KYC routes (signed upload, the same size/type limits, the same Fernet encryption for PAN/Aadhaar numbers).
- **The writer lane (first use):**
  - `device` + fresh rights per call + the company scope + Emergency Lock 409 with nothing written;
  - 30 writes/min per link + a per-process cap → 429 SLOW_DOWN + Retry-After;
  - **a required `Idempotency-Key`**, with (link, key) → the stored final response for 24 h (a replay returns it and writes nothing). A key reused with a different body → 422 IDEMPOTENCY_MISMATCH.
  - The writer lane is generic, so BKA3b/3c/5a/life reuse it unchanged.
- Audit: the website's own audit rows, with the existing owner-app "via app" tag.
- No PIN-freshness stamp for customers (not money). It's added in the money-write pockets.

## Requirements
- REQ-1492 [event] When a linked person searches customers, the server shall return what the website search returns to that person.
- REQ-1493 [event] When a linked person creates a customer with a new Idempotency-Key, the server shall create it exactly as the website would.
- REQ-1494 [unwanted] If the same Idempotency-Key is sent again, then the server shall return the first response and create nothing.
- REQ-1495 [unwanted] If a write has no Idempotency-Key, then the server shall refuse it with 422 and write nothing.
- REQ-1496 [unwanted] If the person lacks the website right, then the server shall refuse with the website's error and write nothing.
- REQ-1497 [state] While the company is locked, every write shall answer 409 and write nothing.
- REQ-1498 [unwanted] If a link sends more than 30 writes in a minute, then the server shall answer 429 SLOW_DOWN with Retry-After.

## Quality
```
Q-1457  Tag: Trust.SameAsWebsite
        Scale: differences between an app-created and a website-created customer (all fields, numbers, audit rows, KYC docs) for the same input
        Meter: lab twin runs on one copy, 50 varied inputs incl. co-applicants + KYC
        Must: 0
        Plan: 0
Q-1458  Tag: Safety.DoubleTap
        Scale: extra customers created by replays / double taps / network retries
        Meter: lab, 200 replays incl. concurrent duplicates
        Must: 0
        Plan: 0
Q-1459  Tag: Numbers.GapFree
        Scale: gaps in customer numbers after mixed app/website creates with failures
        Meter: the BK3 gap check
        Must: 0
        Plan: 0
Q-1460  Tag: Speed.Website
        Scale: website p95 change while 10 phones create/search customers
        Meter: the Q-252 method
        Must: ≤ 15 %
        Plan: ≤ 10 %
```
