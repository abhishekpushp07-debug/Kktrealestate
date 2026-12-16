# Independent Database & Data-Model Review (Reviewer B)

Read-only review at HEAD (commit `9adb562`). Inspected: `backend/db.py`, `services/invariants.py`,
`services/validators.py`, `services/money_snapshot.py`, `services/booking_lock.py`, `services/audit_archive.py`,
`uow.py`; live read-only queries (`mongosh`, `collStats`, `$indexStats`, `explain` inputs) on `test_database`,
`kkt_medium`, `kkt_volume` on localhost. No database was written to; no test suite was run.

## Score: 82 / 100

Rubric (weight → earned):
- Canonical data forms — money/dates/ids/enums (20 → 19): integer paise everywhere, consistent date model, clean enums.
- Uniqueness & numbering race-safety (15 → 14): atomic counters, business-key unique indexes applied & verified.
- Referential integrity (15 → 14): no orphans found on any of the three DBs.
- Ledger / money model & drift detection (20 → 19): append-only guard, money_rev snapshot drift repair, 0 money mismatches.
- Indexes — coverage vs bloat (15 → 10): every hot query indexed, but confirmed redundant/0-access indexes never dropped.
- Multi-company readiness (10 → 4): numbering, uniqueness and 4 collections are not company-scoped yet (planned Phase 4).
- Growth / retention / backups (5 → 2): unbounded audit growth, GridFS backups co-located with data.

Verdict: **READY WITH FIXES** — no Critical/High; four Medium and two Low items, all with concrete evidence below.

## Strengths (brief, evidence-backed)
- **Money is canonical integer paise.** 0 non-integer money fields across all three DBs (audit §2, re-confirmed:
  `bookings.agreement_value_paise`, `payments.amount_paise`, `demands.*_demand_paise` all BSON int/long). Collection
  validators carry `$expr` invariants (cash+account == agreement; demand split sums) — `services/validators.py:191,215`.
- **Dates are consistent per role.** Business-day fields are `YYYY-MM-DD` strings (`payment_date`, `due_date`,
  `booking_date`, `ledger_entries.date`); event timestamps are ISO-8601 datetimes (`created_at`, `posted_at`,
  `cleared_at`). Sampled 400 rows/field, no mixing. TTL needs are met with Date mirror fields (`refresh_tokens.expires_dt`).
- **Business-key uniqueness is enforced in the DB and verified live.** `kkt_volume` carries `uniq_waiver_number`,
  `uniq_cn_number`, `uniq_refund_number_bucket`, `uniq_ledger_seq`, `uniq_live_booking_per_flat`, `uniq_lead_number`,
  `uniq_member_no` (3G G-01/G-11/G-12 confirmed applied, not just coded).
- **Ledger integrity holds.** Per-booking `seq` gap-free and unique (sampled top-5 by size: 1..58, no dups/gaps);
  `money_snapshot` valid for 82/82 bookings on `test_database` (rev == money_rev) — drift detection/repair is wired and healthy.
- **No orphans.** payments/demands/ledger/refunds/waivers → bookings, bookings → flats/customers, flats → bookings:
  0 breaks on `test_database`, `kkt_medium`, `kkt_volume`.
- **Numbering is race-safe** (`utils.next_number`: atomic `find_one_and_update $inc`, unique `(scope,key)` index) and a
  cross-process/replica booking lease (`services/booking_lock.py`) serialises read-modify-write money flows.

## Data catalogue (test_database; 108 collections, headline set)
| Collection | Purpose / owner module | ~docs | Key fields | Notable indexes | Growth |
|---|---|---|---|---|---|
| audit_logs | immutable audit = outbox (events/audit_diff) | 469,998 | id, entity_type/id, action, company_id, created_at, snapshot_ctx | 13 idx / 210 MB | **unbounded, dominant** (payment.post 187k rows) |
| notifications | user/customer alerts | 15,280 | user_id, read, created_at | 5 | high, archived read>24mo |
| login_events | auth log | 11,679 | email, ip, success, created_at | 5 | high, archived |
| ledger_entries | derived two-sided ledger (rebuilt per booking) | 3,026 (fast-count 5,918) | booking_id, seq, type, *_paise | 6, `uniq_ledger_seq` | booking-driven |
| payments | receipts (payments/allocation) | 1,683 | receipt_number, booking_id, amount_paise, status, payment_date | **26 idx** | booking-driven |
| demands | bills (dues_engine) | 600 | demand_number, booking_id, installment_seq, *_paise, voided | 16, `uniq_demand_number` | booking-driven |
| bookings | booking + pricing snapshot | 82 | booking_number, flat_id, customer_id, agreement_value_paise, money_rev, ledger_rev, money_snapshot | **26 idx** | slow |
| flats | inventory (inventory/pricing) | 186 | block_id, flat_number, status, display_state, price_paise, hold.expires_at | 18 | slow |
| customers | CRM | 82 | customer_code, phone, pan_hash, company_id, is_active | 21, `uniq_active_phone` | slow |
| leads / site_visits | pipeline | 123 / 87 | lead_number/visit_number, status, next_follow_up_at | 17 / 6 | medium |
| refunds / waivers | cancellation money | 3 / 6 | refund_number+bucket / waiver_number, cn_number | unique keys | booking-driven |
| counters | numbering | 21 | scope, key(FY), seq | unique `(scope,key)` | tiny |
| project_summaries / block_summaries / customer_summaries / dashboard_snapshots / monthly_buckets | read models | 3/6/82/1/2064 | scope ids + figures + `__v` | per-scope unique | derived |
| companies | tenant root | 1 | id, short_code, time_zone | `uniq_company_short_code` | tiny |

## Findings

| id | sev | collection / area | evidence | impact (plain words) | recommended fix |
|---|---|---|---|---|---|
| DB-01 | Medium | indexes (all hot collections) | `audit_logs.entity_type_1_entity_id_1` (19.9 MB) is a strict prefix of `audit_entity_created` (35.1 MB) → redundant; `ks_company_created_at_id` 36.7 MB with **0 accesses in 8.6 h** uptime (`$indexStats`). `payments` has **26** indexes (5 at 0 accesses incl. `ks_company_receipt_number_id` — `receipt_number` is already globally unique); `bookings` 26, `customers` 21 (three near-identical company+phone indexes), `flats` 18. 3G M-05 flagged this "listed for Phase 3I"; 3I closed and the indexes are **still present**. | Every write to payments/bookings updates ~26 index trees; on the biggest collection (audit_logs) ~20 MB of RAM/disk is pure duplicate today and scales to multiple GB at the planned 150 M rows. Slower writes, larger backups, wasted working set. | Drop the confirmed prefix-duplicate and 0-access indexes after a 7-day `$indexStats` window on the live cluster: start with `audit_logs.entity_type_1_entity_id_1`, `bookings.{search_booking_number redundant vs ks_company_booking_number_id, c360 vs customer_id}`, `payments.ks_company_{receipt_number,amount_paise,payment_date,created_at}_id`, and the duplicate company+phone trio on customers. Add an index-count ceiling to `test_index_snapshot.py`. |
| DB-02 | Medium | multi-company readiness (numbering + uniqueness) | `counters` keyed by `(scope, FY)` only, **0 % `company_id`** (`{scope:"booking_number",key:"2526",seq:3671}`); global unique indexes `payments.receipt_number_1`, `bookings.booking_number_1`, `customers.customer_code_1`, `demands.uniq_demand_number`, `construction_stages.name_1`, `waivers.uniq_waiver_number` carry **no company_id**. `ledger_entries` 0 % company_id (3,026 rows), as do `locks`, `read_model_marks`. | When company #2 is added (Phase 4, F-24) its first booking reuses number `BK-2526-0001`, which the global unique index already holds → DuplicateKey rejects a real booking; or two companies silently share one running counter. Ledger/lock rows cannot be isolated or indexed company-first as the perf standard requires. | Phase-4 work (do not build now): make counters `(company_id, scope, key)`, rebuild every business-key unique index as `(company_id, …)`, and backfill `company_id` onto ledger_entries/locks/read_model_marks. Flagging as a readiness gap, not a current-data defect. |
| DB-03 | Medium | flats — hold expiry not DB-enforced | `kkt_volume`: 4 flats `status:"Hold"` with `hold.expires_at` missing. The sweep `services/inventory.py:372` queries `{"status":"Hold","hold.expires_at":{"$lte":soon}}` — a null/absent expiry can never match `$lte`. No `$jsonSchema`/`$expr` validator requires an expiry on Hold. App paths now 422 (F2), but seeders/migrations/raw writes bypass that and such rows already exist. | A held flat with no expiry is removed from sellable inventory and the 15-minute auto-release sweep will never free it — the unit is silently stuck on Hold forever. | Add a startup repair + System-Health line that lists `Hold` flats without a valid future expiry (owner rule forbids inventing one), and a `demands`-style partial `$expr` guard rejecting new `status:"Hold"` without `hold.expires_at`. Clean the 4 known rows via the audited inventory path. |
| DB-04 | Medium | audit_logs growth / retention / backup | `test_database`: audit_logs 469,998 rows / 1.19 GB data / 210 MB index on a demo with only **82 bookings** (nightly reseed keeps audit_logs, so it grows ~linearly forever on preview); `audit_logs_archive` is **empty** because the retention window is 24 months (`DEFAULT_RETENTION_MONTHS = 24`) and all data is < 2 months old. Owner rule keeps history forever; `audit_archive._move` only relieves the hot collection after 24 months and `*_archive` grows forever. Backups live in GridFS **inside the same cluster** (handoff §1, backlog #8). | At 10,000 bookings over 5 years audit_logs projects to ~150 M rows / ~370 GB with ~70 GB of indexes — all in the hot working set for the first 24 months, inflating RAM, backup size and restore time. Co-located backups are not disaster recovery. | Confirm the monthly archive job actually runs on the live leader and expose its last-run on System Health; consider a shorter hot window (e.g. 6–12 months) for audit_logs/login_events given "move, never delete"; add an off-cluster backup copy and a periodic restore drill (`tools/restore_drill.py`). |
| DB-05 | Low | small data-quality carry-overs | `kkt_volume`: 22 demands dated before their booking (3G L-02, seeder back-date, still present); `ledger_entries` fast metadata count 5,918 vs real 3,026 (drift from delete+insert rebuilds). `demands` partial unique index filter is `installment_seq:{$type:"int"}` — if a seq were ever stored as `long`/`double` the duplicate guard would silently stop applying (today all 3,415 rows are int32, so no live impact). | Cosmetic/robustness only; no money or availability impact today. | Fix the volume seeder date order; run `validate()`/`compact` on ledger_entries to refresh metadata; widen the partial filter to `{$type:["int","long"]}` to harden the installment-uniqueness guard. |

## Conflicts with owner rules — owner to decide
- **DB-04 retention window.** Shortening the audit_logs hot window to control RAM/backup size partly tensions with the
  owner's "keep all history forever / archive = move, never delete" rule (overview Phase 3I). Archiving still keeps every
  row in `*_archive`, so nothing is deleted — but the owner should confirm the hot-window length (currently 24 months).
- **DB-03 Hold expiry.** The owner rule forbids inventing a hold expiry. The recommended fix therefore only *reports and
  guards*, it does not back-fill an expiry — owner to confirm how the 4 existing expiry-less Hold rows should be cleared.

## Top 5 actions
1. **DB-03** — add a System-Health report + write-time guard for `Hold` flats missing a future expiry; clean the 4 known rows (stuck inventory, user-visible).
2. **DB-01** — drop the confirmed prefix-duplicate / 0-access indexes after a 7-day live `$indexStats` window; cap index count in the snapshot test.
3. **DB-04** — verify the monthly archive job runs live, surface its last run, and add an off-cluster backup + restore drill.
4. **DB-02** — schedule the Phase-4 re-keying of counters and every business-key unique index to `(company_id, …)` before any second company is onboarded.
5. **DB-05** — harden the installment-uniqueness partial filter to `int`+`long` and refresh ledger_entries metadata.

## Limitations
- Read-only; no writes, no test suite, no `explain()` executed (inputs inspected). Live Atlas replica-set status,
  connection limits, and whether the nightly archive/backup jobs actually fire on the live leader are **not visible from
  this pod** — DB-04 is partly an open question requiring live confirmation.
- Severity counts: **Critical 0 · High 0 · Medium 4 (DB-01..04) · Low 1 (DB-05)**.
