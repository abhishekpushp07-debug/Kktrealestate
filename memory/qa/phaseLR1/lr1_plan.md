# LR1 plan: Launch reset (release 12.3.0)

Scope: the signed-in company only (`cid` = the Owner's company). Each row is matched with `company_scope.company_match`
(company_id = cid; for the home company, legacy rows without company_id too). A column marks the switch position:
- **K** = "Keep my setup" ON (default)
- **F** = OFF, "Start completely fresh"

## 1. Company-scoped collections (core/company_scope.SCOPED)
| Collection | K | F | Note |
|---|---|---|---|
| customers, customer_merges, family_members, portal_accounts, portal_refresh_tokens | delete | delete | customers and their portal logins |
| leads, site_visits, brochure_downloads, brochure_tokens | delete | delete | |
| bookings, demands, payments, ledger_entries (raw), refunds, waivers, contra_entries, cash_openings, loan_disbursements, loan_repayments, loan_notices | delete | delete | money records |
| doc_numbers, number_skips, counters | delete | delete | numbering restarts at 1 in the current FY format (counters are keyed by FY) |
| generated_documents, doc_share_links, doc_verifications, letter_queue, exports, export_jobs, history_exports, history_export_chunks, report_books, report_book_chunks, import_batches | delete | delete | generated output and share links |
| communications, messages, reminders, notifications, notifications_archive | delete | delete | |
| service_requests, service_tickets, support_tickets, owner_app_idempotency | delete | delete | |
| files, uploads, media_uploads, documents | delete the rows of deleted records | same + project / tower / flat / milestone ones | see §3 |
| audit_logs, audit_logs_archive | **keep** | **keep** | append-only by design (Phase K, services/immutable.py); see §5. The new "Launch reset" row is added |
| block_summaries, customer_summaries, project_summaries, dashboard_snapshots, monthly_buckets, cache, cache_stamps, report_cache, integrity_reports | delete, then rebuilt | delete, then rebuilt | read models |
| projects, blocks, flats, parking_slots, rate_cards, payment_plans, payment_plan_assignments, construction_stages, construction_stage_plans, construction_photos, project_loans, jewel_assignments, notices | **keep**; flats / parking set back to Available | delete | project-bound setup |
| cms_pages, cms_posts, cms_banners, cms_gallery, cms_media, cms_people, cms_testimonials | keep | delete | website content |
| settings, company keys only (COMPANY_SETTINGS) | delete integrity_last_report, integrity_last_heal, example_booking_id, alerts_notified; keep the rest | same | platform-wide keys are never touched |
| users, roles, user_direct_permissions, user_home_layouts, refresh_tokens, owner_app_links | keep | keep | staff logins, PINs, phone links, sessions |
| master lists: allocation_categories, amenities, area_types, block_types, flat_types, room_types, plc_types, charge_types, payment_modes, hold_reasons, document_types, catalogue_items, service_categories, spec_categories, spec_items, parking_slot_types, bank_accounts, message_templates | keep | **keep** (default, see §5) | |
| templates: payment_plan_templates, stage_plan_templates, tower_templates, floor_plan_templates, milestone_templates | keep | **keep** (default, see §5) | |
| site_settings, powerful_views, report_presets, report_views, staff_requests | keep | **keep** (default, see §5) | |

## 2. Global collections
- **Never touched:** companies (only the company's own `launch_reset` field is written), backup_runs, job_runs, platform_*,
  scope_*, migrations, permissions, locks, rate_limits, served_hosts, host_proofs, speed_samples, idempotency_*,
  test_email_sink, read_model_*, demo_marker, el_codes, el_tries, el_blocks, signup_requests, storage_ledger,
  backup_files.*, upload_parts, oa_doc_files, owner_reset_tokens.
- **login_events / login_events_archive:** rows of this company older than 30 days are deleted; the last 30 days are kept.
- **trends_watermarks:** this company's rows are deleted and rebuilt.
- **flat_status_undo:** an undo item naming a flat of this company is deleted. No company_id on the row, so it is matched
  by flat id; otherwise an undo after the reset could bring back "Booked".

## 3. Storage files
- DB rows are deleted for files, uploads, media_uploads and documents that belong to deleted records. That means:
  - entity_type booking / customer / co_applicant / lead / ticket / payment / demand / refund;
  - or any row carrying a booking_id / customer_id;
  - in F also project / block / flat / milestone.
- Kept: company logo / letterhead (entity_type company), CMS media in K.
- Rows with no owner at all are **kept** (default KEEP).
- **The storage objects themselves are KEPT** (default KEEP, see §5): the backup is a database backup, so deleting the
  objects would make it un-restorable. Orphaned objects are harmless and can be cleared after launch.

## 4. Order (crash-safe, like first_launch: lock first, remove last)
1. Checks:
   - Owner of this company: users.is_company_owner, or the bootstrap owner of the home company (staff_auth.is_owner);
     everyone else gets 403. That includes Super Admin, staff and Platform Owner tokens; owner-app keys are not ERP tokens
     and get 401/403.
   - The phrase `RESET <company code> FOR LAUNCH`.
   - The Owner's PIN.
   - No run in the last 10 minutes (unless finishing an interrupted one).
2. Backup: `backup_py.run("launch reset")` must come back verified. If it does not, the run stops: nothing deleted, not
   locked.
3. Lock: `companies.launch_reset = {state: running, run_id, backup_id, keep_setup, step}`.
   - Every worker refuses staff sign-ins, ERP calls and owner-app calls of non-Owners within 2 s (lock_loop), the
     running worker at once.
   - The answer is 409 LAUNCH_RESET "Launch reset in progress — back in a few minutes".
4. Delete per §1–§2, then a second sweep (anything a background job wrote meanwhile).
5. K: flats → Available (booking / hold fields cleared, prices untouched); parking back to Attached / Available.
6. Counters recompute (`services.counters.recompute_all`), read models rebuilt (`hard_purge._rebuild_reads`), then the
   integrity report (`services.integrity.integrity_report`) is stored as integrity_last_report.
7. One audit row `admin.launch_reset`: who, when, the switch, the counts, the backup id.
8. Unlock last: `launch_reset.state = done`, finished_at.
- An interrupted run stays `running`, so the company stays locked. The page offers "Finish the reset". The re-run skips
  the backup (the first verified backup is the pre-reset state) and repeats steps 4–8. Every step is idempotent.

## 5. Ambiguous → chosen default (KEEP where the Owner might want it)
- **Activity history (audit_logs) is KEPT in both positions.** The spec says "test-era activity history" goes. But audit_logs
  is append-only by design (Phase K: delete_* is refused on the app connection), and removing it would need the raw
  bypass against a hardening rule. The Owner keeps a complete trail, and the "Launch reset" row marks where launch
  begins. Old rows naming deleted records just show those records as gone.
- **Master lists and templates in F:** kept. The spec says F deletes "all setup", but without payment modes, flat types and
  so on a fresh company cannot book until they are rebuilt by hand. The Owner can still delete them himself.
- **site_settings, saved report views / presets, staff join requests:** kept (settings and filters, not test business).
- **notices, construction_photos, jewel_assignments, project_loans:** treated as project setup (K keeps, F deletes).
- **Storage objects:** kept (§3).
- **Files with no owner:** kept.
- **Story / story_mode / visit_settings / sla_hours / density_default / roles_version / catalogues_version** (company
  settings): kept.
- **Numbering formats:** kept in both (the counters restart; the formats stay).
- **Owner app:** the mobile app is not touched (rule). During a run it gets 409 LAUNCH_RESET with the message above, and
  its generic error handling shows it as a refusal. A dedicated cover screen would need a mobile change, which is listed,
  not built.
