# MC1 to-do, in order (from the MC0 data map)

1. **Company guard first, not 981 edits.** Add one company-scoped database layer for the business and read-model collections:
   - It takes the company from the request (signed-in user, or the host for the portal and public site).
   - It adds it to every read and write filter.
   - It refuses an unscoped business query outside named platform jobs.

   Then turn `test_scope_check_report_only` into a failing gate whose allowed count only goes down from the **981 baseline**, to 0 for business reads.
2. **Give every business row a company.**
   - Backfill `company_id`, with counts checked before and after:
     - `ledger_entries` (3,035 rows; money)
     - `doc_verifications` (1,562)
     - `letter_queue` (522)
     - `portal_refresh_tokens`
     - `report_book_chunks` / `history_export_chunks`
     - `cache_stamps`
     - the stray `refresh_tokens` / `charge_types` rows
   - Decide what the 98 company-less system rows in `audit_logs` become.
   - New writes must always carry `company_id`.
3. **One number series per company.**
   - `counters` becomes keyed by (company, series, key).
   - The 13 number-series unique indexes become (company_id, number): `booking_number`, `receipt_number`, `demand_number`, `lead_number`, `customer_code`, `ticket_number`, `visit_number`, `waiver_number`, `cn_number`, `refund_number`, `number_skips`, `doc_verifications.code`, `counters`.
   - KKT's existing numbers must not change; prove it with Q-96 and the FIN golden.
4. **Split settings.**
   - Per-company keys get a company: `sla_hours`, `visit_settings`, `story` / `story_mode`, `density_default`, `catalogues_version`, `roles_version`, `example_booking_id`, `alerts_notified`.
   - Backup, migration, seed, integrity and storage keys stay platform-wide.
5. **Remove "first company" reads.** Replace every `companies.find_one({})`:
   - `auth.py:260/502`, `portal.py:105`, `public.py:42`, `visits.py:82`, `catalogues.py:416`, `templates.py:1195`, `admin.py:283/320`.
   - Use the request's company (user), or the company of the host for the portal and public site.
6. **Portal and public site by host.** Map host to company (`served_hosts`). The host-keyed caches (`public.py:52/60`) are then company-safe.
7. **Caches and read models.** Check the 41 cache sites; all keys carry company, user, project or host today. Also:
   - make `cache_stamps` per company;
   - make the read models (`dashboard_snapshots`, `monthly_buckets`, `*_summaries`, `report_cache`) rebuild per company;
   - review `utils.py:224` (key = hash of the query) once queries are guarded.
8. **Storage folders per company.** Add a company folder to the 113 path sites (`kkt-erp/…`, `kkt-docs/…`). KKT's existing paths stay readable.
9. **Jobs per company.** `dues_engine`, `integrity`, `overdue_reminders`, `overdue_notifications`, `audit_archive`, `letter_reconcile`, `outbox_reconcile` and `read_model_flush` loop over companies and record their runs per company. Backups stay platform-wide.
10. **Exports, searches, notifications.** The 30 export routes, 4 searches and 11 notification-insert sites are re-checked after item 1, with a cross-company leak test that uses a second company.
11. **Decisions for the orchestrator:**
    - `users.email` unique across the platform, or per company?
    - `construction_stages.name` per company?
    - What becomes of the company-less audit system rows?
12. **Later (MC4):**
    - Company name, brand, GSTIN and letterhead from the company record instead of "KKT …" (export footers and author, MFA issuer, CMS default).
    - Time zone per company instead of the IST constants (visits ICS, schedules).
    - Make the "P5" (306 lines), "KKT" (51) and "Counter" (2) wording configurable.
