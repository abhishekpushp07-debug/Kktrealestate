# Phase DS1: Big, connected test data in a separate TEST company (preview)

- Version: phase-ds1 (tooling + preview data only; no app code)

## Goal
The owner wants a large, perfectly connected data set to test with. His words (2026-12-06): "200 customer 5 project 20 tower har tower 15-20 floor ka. And random nahi step wise connected dalna. Alag alag stage dalna tower ka. Perfect data dalo test krna hai."

He chose live via the "safe way":
- **DS1 (this pocket):** the data goes today into a NEW, separate TEST company on preview.
- **DS2:** builds a Platform-console "create TEST company / fully delete TEST company" for Release 8.
- **DS3:** after he publishes, runs the SAME tool on billpe.com.

So this tool must use only what works on live:
- the public HTTP API;
- explicit past dates in request bodies;
- normal logins and normal rate limits.

KKT and every other company must stay exactly as they are.

## Decisions (orchestrator)
- **Company (preview only):** create it through the existing preview sign-up flow, using a sink email `…@kkt-test.invalid`, so it is marked `is_tscheck`.
  - Name: "TEST Sunrise Infra". Standard English wording: "Cash", the ₹2 lakh band, the Include/Ignore pop-up.
  - Owner phone + 6-digit PIN, plus 5 staff (2 Sales, 1 Accounts, 1 Project Admin, 1 view-only). Each staff member asks to join with the company code and is approved by the owner, as in the product.
  - All logins go into /app/memory/test_credentials.md (new top section).
- **Write path:**
  - Every record is written through the app's HTTP API as a logged-in user of that company, against the preview backend.
  - Allowed: dates in the request bodies (booking_date, payment_date, visit date, completed_on, …).
  - NOT allowed: X-As-Of, bypass tokens, `SEEDER_AS_OF_ENABLED`, direct DB writes.
  - So History shows the real time each entry was made. That is accepted and must be stated in the report.
- **The tool:** `backend/tools/test_company_seed.py`.
  - Input: base URL + company code + owner phone + PIN (from env, never on the command line).
  - Deterministic: a fixed RNG seed, the same plan every run.
  - Resumable and idempotent: a state file under /root/ds1/; a rerun tops up to the targets and never duplicates.
  - Paced under the per-user write limit (≤ 100 writes/min per user), using several of the company's own users if needed.
  - Refuses to run without `--company-code`. Refuses KKT (KK0001), any company not created for this purpose, and any company that already has data the tool did not make.
- **Checker:** add a `--company <code>` option to `tools/story_logic_check.py`. Read-only; the KKT default stays the same.
- **Branch:** `ds`, from main after TF. Tools only. Not merged now; it goes into Release 8 with DS2.
- **Safety net:** before the first write, take a full mongodump archive of the preview DB `test_database` under /root/ds1/ (≥ 1.5 GB disk must stay free).
- **The data plan (the builder may refine the numbers, but not the rules):**
  - **Projects:** 5, launched on staggered dates (about Apr 2025, Jul 2025, Oct 2025, Feb 2026, Jun 2026). Each has its own name, city and payment plans:
    - a construction-linked plan tied to the tower stages;
    - a down-payment plan;
    - a flexi plan.
  - **Towers:** 4 per project = 20. Each tower has 15–20 floors (not all equal), 4–6 flats per floor and 2–3 flat types with their own prices.
  - **Tower stages:** each tower has a stage list of foundation, plinth, one slab per floor, brickwork, plaster, finishing and possession. The 20 towers sit at clearly DIFFERENT stages:
    - not started;
    - foundation or plinth;
    - early slabs;
    - middle slabs;
    - top slab;
    - finishing;
    - ready for possession.
    Each completion is dated after the one before it and after the project's launch.
  - **Customers:** 200 booked customers, more in older projects. Each follows lead → 1–3 site visits → booking (on or after the last visit) → the booking-stage bill → a bill for every stage completed after booking, as the plan says → receipts.
    - Most pay on time.
    - About 15 % pay late.
    - About 10 % are overdue today.
  - **Leads that never booked:** about 60 more (lost, follow-up pending, visited but not booked).
  - **Real-life mix:**
    - about 6 cheque bounces, each paid again later;
    - about 5 cancellations (flat released, refund paid after the cancellation);
    - about 40 home loans (bank disbursement receipts);
    - TDS on bookings with an agreement value ≥ ₹50 lakh;
    - a broker on about 50 bookings, with fixed ₹ and % commission;
    - a cash component on about 20 bookings, some crossing the ₹2 lakh band;
    - a discount on about 15 bookings;
    - 2 waivers with owner approval.
  - **Dates:** nothing is dated in the future. The whole set spans April 2025 → today.

## Functional requirements
- REQ-1217 [always] The system shall keep every app-code file byte-identical to main during this pocket.
- REQ-1218 [always] The seeder shall write every record through the app's HTTP API.
- REQ-1219 [unwanted] If the target company is KKT, then the seeder shall refuse to start.
- REQ-1220 [unwanted] If the target company already holds records the seeder did not create, then the seeder shall refuse to start.
- REQ-1221 [event] When the seeder finishes, the system shall hold exactly 5 projects in the TEST company.
- REQ-1222 [event] When the seeder finishes, the system shall hold exactly 20 towers in the TEST company, each with 15 to 20 floors.
- REQ-1223 [event] When the seeder finishes, the system shall hold exactly 200 booked customers in the TEST company.
- REQ-1224 [event] When the seeder finishes, the system shall show each of the 20 towers at its planned construction stage.
- REQ-1225 [always] Every booked customer shall have a lead dated on or before the first site visit.
- REQ-1226 [always] Every booking shall be dated on or after that customer's last site visit before booking.
- REQ-1227 [always] Every stage bill shall be dated on or after both its booking and its stage completion.
- REQ-1228 [always] Every receipt shall be dated on or after its booking.
- REQ-1229 [always] No seeded record shall carry a business date later than today.
- REQ-1230 [event] When the seeder is run a second time, the system shall add 0 duplicate records.
- REQ-1231 [always] The TEST company's Home, Collections, Outstanding, Dues & Ageing and customer ledgers shall agree to the rupee.
- REQ-1232 [always] Every other company's records shall stay unchanged by this pocket.
- REQ-1233 [event] When the owner logs in to the TEST company with its code, phone and PIN, the system shall show its 5 projects on Home.
- REQ-1234 [optional] Where `story_logic_check.py --company <code>` is given, the checker shall check that company only.

## Quality requirements
```
Q-270  Tag: Data.Chronology
       Scale: violations found by story_logic_check --company <TEST code> (future dates, lead/visit/booking/bill/receipt order, refund after cancel, bill after stage)
       Meter: the checker, once after the first run, once after a rerun
       Must: 0
       Plan: 0
Q-271  Tag: Data.Shape
       Scale: differences from the plan (5 projects; 20 towers; floors per tower in 15..20; 200 booked customers; ~60 unbooked leads; mix counts within ±20 % of the plan)
       Meter: read-only counts via the API as the TEST owner
       Must: exact for projects / towers / floors range / 200 customers; mix within ±20 %
       Plan: exact
Q-272  Tag: Money.TieOut
       Scale: rupee difference between Home, Collections (Bank-wise + Cash), Outstanding, Dues & Ageing and the sum of customer ledgers for the TEST company
       Meter: tie-out over the API (the money tie-out tool used in release gates, pointed at the TEST company)
       Must: ₹0
       Plan: ₹0
Q-273  Tag: Isolation.Others
       Scale: changed documents or figures in KKT and every other company, before vs after the seed
       Meter: per-company counts + per-collection hashes of other companies' documents + KKT Home / Collections / Outstanding figures, snapshot before and after
       Must: 0 changes
       Plan: 0
Q-274  Tag: Numbers.Gapless
       Scale: gaps in the TEST company's booking, receipt, tax-invoice, demand and visit number series
       Meter: read-only scan after the run
       Must: 0 for booking / receipt / tax invoice; demand and visit gaps listed (BK2 is not merged yet)
       Plan: 0 everywhere
Q-275  Tag: Seed.Gentle
       Scale: 5xx answers to the seeder; website p95 for a KKT staff loop during the seed vs before
       Meter: the seeder's own log; a small interleaved KKT staff loop during the run
       Must: 0 × 5xx; KKT p95 ≤ +15 %
       Plan: 0; ≤ +5 %
Q-276  Tag: Seed.Repeatable
       Scale: records added by a second run on finished data
       Meter: counts before / after a rerun
       Must: 0
       Plan: 0
```
