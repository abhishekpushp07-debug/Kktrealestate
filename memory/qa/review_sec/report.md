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
