# MC0 data map: where "one company" is assumed today (2026-11-30)

This is a read-only scan of the code (AST) and the preview database, made by `backend/tools/mc0_map.py`. The machine form is `data_map.json`, which lists every item with its file:line. Nothing in the app was changed.

## Headline numbers
- **Collections: 137**
  - 102 hold business data, 10 are read models or caches of business data, 19 are operations/telemetry, and 6 are platform-wide by design (`companies`, `permissions`, `migrations`, `served_hosts`, `host_proofs`, `demo_marker`).
  - 132 exist in the preview database. 5 are named in code but empty or not created yet: `export_jobs`, `integrity_reports`, `loan_notices`, `redis_usage`, `support_tickets`.
- **Database query sites: 2,577**
  - 442 filter by company in the call itself.
  - 943 have the company set earlier in the same function.
  - 211 are platform/ops by design.
  - **981 are not scoped by company.** Of these, **711 are reads on business data** (High) and 270 are writes or dynamic access (Medium). **981 is the MC1 baseline** for the scope check.
- **Cache keys: 41 sites.** No cache is keyed by nothing. 3 rely on something other than the company (Medium): two public-site caches keyed by host, and the list cache keyed by a hash of the query.
- **Unique indexes: 96.** 13 are **number series shared by every company** (High). 3 enforce one value for the whole platform (Medium): `users.email`, `settings.key`, `construction_stages.name`.
- **Settings docs: 41, none with a company.**
- **Number counters: 37 rows in `counters`, none with a company**, keyed only by series and key.
- **Routes: 759** (method + path). Exports: 30. Searches/lookups: 4.
- **Background jobs: 8 named** (`dues_engine`, `integrity`, `overdue_reminders`, `overdue_notifications`, `audit_archive`, `letter_reconcile`, `outbox_reconcile`, `read_model_flush`), plus 18 tasks started at startup.

## High risks, worst first
1. **Unscoped reads of business data: 711 sites.** One company could see another's records, or a lookup by number or id could return the wrong company's row.
   - **By collection:** bookings 82, flats 73, demands 55, settings 48, projects 47, blocks 44, payments 38, users 29, ledger_entries 21, roles 16, flat_types 16, customers 15, refunds 13, audit_logs 11.
   - **By file:** `routers/portal.py` 54, `routers/public.py` 36, `routers/master.py` 27, `routers/bookings.py` 22, `services/integrity.py` 22, `routers/blocks.py` 19, `services/hard_purge.py` 19, `routers/auth.py` 15, `routers/flats.py` 14, `services/media.py` 14, `routers/pricing.py` 13, `routers/reports.py` 13.
   - Many are lookups by id that follow a scoped read. They are safe today only because there is one company.
2. **Money rows without a company:**
   - **`ledger_entries`: 3,035 rows, 0 with `company_id`.** The ledger relies on `booking_id`.
   - Also without one: `doc_verifications` (1,562), `letter_queue` (522), `portal_refresh_tokens` (20), `report_book_chunks` / `history_export_chunks` (export pieces), `cache_stamps` (2).
   - A few stragglers: 98 system rows in `audit_logs`, 6 `refresh_tokens`, 1 `charge_types` row.
3. **Number series are platform-wide.**
   - `counters` (37 rows: booking, receipt, demand, lead, customer, visit, refund, waiver, credit-note and service numbers, and member no.) has no company.
   - 13 unique indexes enforce one series for everyone: `booking_number`, `receipt_number`, `demand_number`, `lead_number`, `customer_code`, `ticket_number`, `visit_number`, `waiver_number`, `cn_number`, `refund_number`, `number_skips.number`, `doc_verifications.code`, `counters(scope, key)`.
   - A second company's "BK-0001" would collide with or follow KKT's.
4. **"The first company" reads.** `companies.find_one({})` decides the company in:
   - the login page name (`routers/auth.py:260`), the MFA issuer (`auth.py:502`), `routers/portal.py:105` and `routers/public.py:42` (customer portal and public site);
   - `routers/visits.py:82`, `routers/catalogues.py:416`, `routers/templates.py:1195`, `routers/admin.py:283/320`;
   - one-time migrations and seeds.
5. **Settings are singletons.** All 41 `settings` docs are platform-wide. Some are really per company: `sla_hours`, `visit_settings`, `story` / `story_mode`, `density_default`, `catalogues_version`, `roles_version`, `example_booking_id`, `alerts_notified`. The rest are platform or ops: backups, migrations, seeds, integrity, storage tests.

## Medium
- **270 unscoped writes or dynamic accesses.** Most writes go by id after a scoped read. The 32 `db[name]` dynamic accesses are in the purge, integrity and backup tools.
- **3 cache keys not tied to a company:** `routers/public.py:52/60` (keyed by host; fine once each company has its own host) and `utils.py:224` (as scoped as its query).
- **Platform-wide unique values:** `users.email` (one login per email across companies — decide in MC1), `settings.key`, `construction_stages.name`.
- **Storage paths:** 113 sites build `kkt-erp/…` and `kkt-docs/…` paths with the environment but no company folder. Copies for a second company would share folders.
- **Background jobs:** the nightly jobs run once over all data. In MC1 they must loop per company and record per company.
- **Exports (30 routes), searches (4) and notification inserts (11)** go through the same unscoped queries counted above.

## Low: single-company wording and assumptions (mostly MC4)
- **Hard-coded KKT names:**
  - "KKT ERP" / "KKT Powerful Reports" as export author and footer (`reports_powerful/export.py`, `routers/history.py`).
  - "KKT" as the MFA issuer fallback.
  - "KKT Constructions" default brand (`routers/cms.py:45`).
  - The seeds (`seed.py`, `seed_phase3.py`: name, legal name, GSTIN, bank account, public-site text).
- **India time:**
  - IST is fixed in `routers/visits.py` (calendar invites `TZID:Asia/Kolkata`).
  - The backup and night schedule use IST.
  - The business day already has a time-zone setting (`routers/settings.py:75`).
- **KKT-specific words to make configurable in MC4:**
  - "P5": 306 lines (170 backend, 136 frontend).
  - "KKT": 51 lines (43 backend, 8 frontend).
  - "Counter": 2 lines.

## How to read the numbers
- **The scope check is a heuristic.** A call is "scoped" if `company_id`, `scope_key(…)` or `cid` appears in the call or earlier in its function. So "scoped (set earlier)" can be over-generous, and "not scoped" includes safe lookups by id. MC1 should not edit 981 call sites one by one; see `mc1_todo.md` item 1.
- **Tests:**
  - `tests/test_mc0_scope.py::test_scope_check_report_only` lists every unscoped site (written to `/tmp/mc0_unscoped_queries.txt`). It never fails in MC0.
  - `test_q188_every_collection_route_and_job_is_in_the_map` fails if a collection (code or test database), route or named job is missing from `data_map.json`. Regenerate with `python tools/mc0_map.py`.
