# Fix round — 3SB code review + security audit + R1 iteration 27 (22 Nov 2026)

## Closing gates (run 4, `gates.log`)
- Full standalone: **1181 passed, 13 skipped, 0 failed** (20 min). Real storage writes this suite: 0 / Supabase 0.
- Replica set (strict transactions), affected files: **100 passed, 1 skipped**.
- R1 tie-out, 32 laws: test_database ✓, kkt_medium ✓, kkt_volume ✓.
- Equivalence kkt_medium vs edf0524 (run 1): 5 IDENTICAL, DIFF EXIT 0. After run 1, only test infrastructure, the
  purge test-name pattern and project-setup 422/cap changed; none of them touch report output.
- Idle timing gate: pass. Pod quiet (no test, fake, replica-set or build processes).

| Finding | What changed | Commit | Tests |
|---|---|---|---|
| H1 shared-object delete | `media.in_use()` scans every collection / nested field that can hold a storage key (files, construction photos, projects photos/covers, attachments, variants, legacy keys, uploads) and respects `deduped`; used by orphan clean-up, reject and post-confirm; photo / file reads fall back to `legacy_storage_key` (logged) | 6283d98 | test_phase3sb_review::test_h1_cleanup_keeps_an_object_a_migrated_photo_still_uses, ::test_h1_missing_supabase_object_falls_back_to_the_kept_original |
| H2 one migration | Mongo lease `media_migration` (services.leader) — one runner across replicas × workers; single-writer report (`runner`); a pass cut by a hot reload resumes and counts each record once | 6283d98 | ::test_h2_two_processes_one_migration_and_resume_counts_once (two real processes) |
| M1 atomic confirm | `find_one_and_update` signed → confirming; failure puts it back; newest KYC wins whatever order confirms finish | 6283d98 | ::test_m1_concurrent_confirms_make_exactly_one_file_row |
| M2 cache vs link life | redirect `max-age` ≤ remaining signed-link life − margin; KYC `no-store` | 6283d98 (+ 3005c29 for the KYC download redirect) | ::test_m2_cache_never_outlives_the_link, test_phase_j4_files (no-store) |
| M3 fail-closed folder | empty / unknown `ERP_PUBLIC_URL` → `env_name()` None → no Supabase routing, uploads stay on Emergent, System Health red | 6283d98 | ::test_m3_unknown_folder_means_no_supabase_routing |
| Gaps: fake faults | fake Supabase: 429 + Retry-After (client honours it, bounded), partial / slow TUS PATCH (resume from server offset), expired signed upload link, read-after-write delay (confirm 409 then 201) | 6283d98 | ::test_fake_429_retry_after_is_honoured_and_bounded, ::test_fake_partial_tus_resumes_from_server_offset, ::test_fake_expired_upload_link_and_read_after_write_delay |
| Gaps: --reload | the preview pod's supervisor runs `uvicorn --reload` (platform-managed, preview only); the repo carries no production start command, so production's flags cannot be verified from here. The H2 lease makes a reload safe either way | — | H2 test |
| Gaps: stale noqa | two removed | 6283d98 | ruff gate |
| R1-a JRN-282 | Compare with last month / last quarter / last FY / custom date (as-of figures through the existing as-of path); change chips on KPIs, lead insight sentence, scope line, Excel compare columns, PDF chips. Money scale ₹ Cr / ₹ L / exact for the whole view: screen, sentences, PDF (cells, KPIs, chart axis), Excel (scaled values + number format, "amounts in" line) | b1a45d9, a112486 | test_phase_r1::test_compare_dates_month_quarter_fy_custom, ::test_compare_with_uses_the_as_of_figures[4], ::test_money_scale_cr_lakh_exact_in_sentences, ::test_money_scale_reaches_excel_and_pdf; test_r1_screens::test_compare_chips_and_money_scale_on_screen |
| R1-b saved view code | views store `preset` + `code`; loading restores the preset (R1-PROJ stays R1-PROJ) | b1a45d9 | test_phase_r1::test_saved_view_restores_its_report_code; test_r1_screens::test_saved_project_view_restores_r1_proj |
| SEC-001 cross-company read | block photos: tower via company-scoped get_or_404 + photos filtered by company; every signed link (photo, file download, variant, book) binds the company in the HMAC and the route re-loads the record with that company; sweep: documents, cms media, attachments, portal and public-token routes were already scoped | 3005c29 | test_sec_audit::test_sec001_company_a_cannot_read_company_b_media (block photos, photo img, file, file download, variant, book, book dl → 404; company swap → 403), ::test_sec001_own_block_photos_still_listed |
| SEC-002 KYC links | `present()` issues KYC links only when the caller passed `kyc.gate` (sales.kyc.reveal + one `kyc.file_reveal` audit row); the file list gates each KYC row; upload answers stay masked; KYC url and variant links ≤ 60 s (variant route refuses longer); KYC redirect `no-store` | 3005c29 | ::test_sec002_one_audit_row_per_kyc_file_listed_and_links_le_60s, ::test_sec002_kyc_variant_link_longer_than_60s_or_expired_is_refused, ::test_sec002_non_reveal_user_gets_no_kyc_link, ::test_sec002_kyc_redirect_is_no_store; test_phase_z2_kyc updated |
| SEC-003 decompression bomb | `Image.MAX_IMAGE_PIXELS` = 52 MP (a 50 MP camera, 8,160 × 6,120 = 49.9 MP, passes) and the bomb warning raised as an error; dimensions from the header (first 64 KB at confirm, head bytes on the server path) refused before decode (422 IMAGE_TOO_LARGE); at most 2 decodes per worker (`services.image_guard.DECODE`) | 2745ca7, d3e3f8d | ::test_sec003_oversize_dimensions_refused_from_the_header, ::test_sec003_oversize_upload_rejected_at_confirm |
| SEC-004 separate prod project | nothing assumes one project: smoke gate keyed by project host; a deployed leader on a fresh URL runs the ≤ 1 KB smoke itself, then buckets, routing, migration; census lists only its own folder; supa.py refuses any write / delete / list / sign under `prod/` from a preview process | 9a162e7 (+ guard in 6283d98) | ::test_sec004_preview_process_never_touches_prod_folder, ::test_sec004_fresh_project_smoke_never_runs_under_the_guard, test_phase3sb_review::test_preview_never_touches_prod_folder |
| Hardening: stored type | at confirm the object is re-stamped with the detected magic type when the browser sent another (≤ 50 MB; larger mismatches refused) — Supabase bucket MIME rules already refuse text/html | c7590bf | ::test_stored_content_type_is_the_detected_magic_type |
| Hardening: secret | no `files-dev` fallback: missing / empty JWT_SECRET stops the import | c7590bf | ::test_no_builtin_file_link_secret |
| Housekeeping | CUST-2627-7891 (no booking) removed by the audited hard purge (dry run first: 1 customer + its summary + 24 buckets); purged numbers now go in the audited skipped-numbers register | 7fadd7c | test_receipt_split::test_hard_purge_refuses_real_data, test_story_logic (gap check) |

Also found and fixed on the way: `yarn build` failed on two lint errors in 3J files (4d4126a — the deploy build
would have failed); suite flakes (flat pool exhausted → own tower, 661666d; migration tests take turns, 10ec7f5);
the real-storage guard counted the source DB's own live rows and failed every session at exit (602451c).

Suite / platform fixes on the way to green: 661666d + 46e0b3a (claim_flat falls back to an own tower), 10ec7f5
(migration tests take turns), 602451c (write guard counts session rows only), 923405d + a1f1061 (fake faults scoped
to one object), 3c4b81c (setup section → 422 not 500; plan-assignment cap 50 → 400; matrix hold wait margin).
Preview data: one Own tower a manual check created was removed by the audited purge.

# Round 3 — deploy prep (22 Nov 2026)

| Item | What changed | Commit | Tests |
|---|---|---|---|
| R1 JRN-293 method analysis | current FY by default (period filter wins); project → month → method; cheque/DD Cleared / Pending / Bounced; home loan line; receipt no. + document; receipts of later-cancelled bookings counted (as Collections does) | 0a8e0f4, 5f3c1f6 | test_round3::test_method_analysis_defaults_to_the_fy_and_ties_to_collections; test_r1_screens::test_method_analysis_tree_cheques_and_receipt_numbers; tie laws "Σ methods (FY) = Collections (same period)", "Σ project → month = Σ methods" |
| R1 JRN-290/292 columns | company summary: area sold, progress %, received P5 / Account / Home loan, refunds owed, Money from all sources; dues list: phone, band, last payment, next due, Due P5 / Due Account; sticky first two columns; the PDF book's wide tables were already landscape | 0a8e0f4 | test_round3::test_company_summary_and_dues_list_carry_the_new_columns; test_r1_screens::test_company_summary_and_dues_list_show_the_new_columns |
| R1 repeated "General" disbursements | test residue, not a join bug: 13 tester loans (12 `tscheck-r0-*` + the `CF-E1A3EB` script loan, python-requests from 127.0.0.1) each with one disbursement. Removed with the audited purge (13 loans, 13 disbursements, 156 repayment rows), which now recognises tester loans | a5719e4 | tie law "Σ disbursement rows = project loans disbursed"; test_round3::test_disbursement_rows_tie_to_project_loans |
| CR-4 lease heartbeat | time-based heartbeat task renews the lease (RENEW/2) whatever one item takes; a lost lease stops the pass before the next switch; `_write_report` refuses a non-holder | 7d2f6c4 | test_round3::test_heartbeat_keeps_one_runner_through_an_item_longer_than_the_ttl (two processes, 5 s item, 3 s TTL), ::test_report_write_refused_for_a_non_holder |
| CR-5 bucket race | POST /bucket 409 / "already exists" = success (then PUT to enforce the settings); `switch_on_until_ready` retries a failed bucket check every 60 s, no restart | 7d2f6c4, 9b0ad9d | ::test_bucket_created_by_another_worker_counts_as_success, ::test_switch_on_retries_a_failed_bucket_check |
| CR-6 confirm rollback | anything failing after the files insert deactivates the row (`rolled_back`) and revives the KYC file it displaced | 7d2f6c4 | ::test_confirm_rollback_removes_the_stray_kyc_row |
| SEC P3-7 secrets | no `export-dev` / `kkt` fallbacks — fail closed; export link signature binds the company and the download re-loads under it; file-link signing moved to services.signing | 9b0ad9d, b14addc | ::test_no_literal_secret_fallback[exports, pdf], ::test_export_link_is_bound_to_the_company |
| SEC P3-8 public media | construction photo: show_on_website on a published project; covers / gallery / CMS: published projects only; staff screens keep covers of unpublished projects via a per-project signature (stamped at write, back-filled at start-up); portal photos now use signed in-app links; parked public site unchanged (public_guard) | 9b0ad9d | ::test_public_photo_needs_show_on_website_and_a_published_project, ::test_unpublished_project_cover_needs_the_staff_signature, test_project_cover, test_phase_5 |
| Suite | hold-expiry matrix step no longer raced by another worker's sweep | 2f9a90e | test_connection_matrix |

## Closing gates (round 3, run 2)
- Full standalone: **1197 passed, 12 skipped, 0 failed**.
- Replica set (strict transactions), 13 affected files: **136 passed, 1 skipped**.
- Tie-out, 35 laws: test_database ✓, kkt_medium ✓, kkt_volume ✓.
- Equivalence kkt_medium vs edf0524: 5 IDENTICAL, DIFF EXIT 0.
- Served bundle = built bundle (`main.0d9d7c29.js`, 200). Timing gate ✓.
- (The first round-3 chain was cut by a pod restart; rerun in full.)

## Deploy readiness (`deploy_check.py`, deployment agent)
- yarn build clean; deployment agent PASS (no hardcoded secrets/URLs, env-only config).
- ERP_PUBLIC_URL live host → `prod`; empty → none (Supabase off, red); preview host → `preview`.
- Start-up twice on a production-like copy (120 collections): the second start-up changes no business collection.
- Fresh separate project (fake standing in for a new real project): smoke → buckets → migration by the lease holder → routing on.
