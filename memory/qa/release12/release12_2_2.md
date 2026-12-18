# Release 12.2.2

Served from `main` at the merge of `cand1222` (tag **phase-release-12.2.2**). Health version 12.2.2.

12.2.2 = **MEM1 + URL1** (tags `phase-mem1` a1213aa1, `phase-url1` 6fff80e8), merged together as cand1222, with the version and openapi bump done on the candidate before the gate (`owner_app_docs --check`: match).

## What changes for people
- **On live (billpe.com): nothing visible.** Live's ERP_PUBLIC_URL is documented as `https://billpe.com` (no path), and for that value every link the server builds stays byte-identical to 12.2.1 (twin test + cross-tree twin, memory/qa/phaseURL1/url1_report.md).
- **On the preview: the links built from ERP_PUBLIC_URL are fixed (URL1).** The preview's saved value ends in `/login`, so before this release:
  - the customer reminder's document link opened the website's landing page instead of the PDF;
  - the Owner PIN-reset email link lost its token (landing page);
  - the staff template preview showed the same broken document link;
  - the portal's `erp_url` carried `/login`.
  Now all four use the site's origin (`scheme://host`), the same rule the storage self-check already uses. A value with a trailing `/` no longer makes `//api/…`. An empty or schemeless value behaves exactly as before.
- **MEM1 (test-only):** the CI build test now builds with build.js's own defaults, as the deploy does, and fails if an inherited setting would reach the build. build.js is unchanged (heap 2048).
- No new route, no data-shape change, no new setting, no key change.

## Startup steps at the next live deploy
- **No new one-time step is added.**
- One-time steps are watermarked per (step, VERSION), so every one-time step re-runs once at this version bump. Measured on a fresh preview copy (12.2.1 watermarks), starting 12.2.2 twice: 
  - Fresh preview copy (private mongod; fake storage; Supabase off), start 1 = the version bump: every one-time step that has work ran once and set its watermark to 12.2.2 (`evidence_1222/mig_watermarks_*`). Background tasks finished in 5.7 s.
    - Steps that report a count: backfill_paid_parts **changed 0** (demands_changed 0), trf1r_flat_display **changed 0** of 88, cnt1_unit_counts **drifted 0** of 9.
    - `redate_receipt_rows` **rebuilt 1 booking**. This is pre-existing: its test looks at payments, not rows, so the same booking is rebuilt at every version bump. A second fresh copy compared before and after the start, ignoring what a rebuild always renews (row ids, `ledger_rebuilt_at`, `ledger_rev`): **0 of 162 bookings and 0 of 162 row sets changed** (`evidence_1222/redate_rebuild_compare.json`). So 0 visible changes, as on every bump since 11.0.0.
  - Start 2 (same build) followed the first start's `startup_done` mark and ran no step (`start2_steps.log`).
  - Collections that changed in start 1 hold only runtime bookkeeping (locks, migrations, settings, system_checks, scope_observations, speed_samples) plus the rebuilt booking's bookings/ledger_entries (rev, rebuilt-at and row ids only).
  - The same lines on the real preview at the release restart: backfill_paid_parts changed 0, redate_receipt_rows rebuilt 1, trf1r changed 0 of 88, cnt1 drifted 0 of 9.

## Gate
- Candidate cand1222 at 48ad2ca3.
- **Full suite once per mode** (standard 4 shards × 1 worker, private mongod, one heavy job at a time):
  - sa: 677 + 400 + 548 + 476 = **2,101 passed, 14 skipped, 0 failed** (done 21:53 UTC)
  - rs: 677 + 402 + 548 + 476 = **2,103 passed, 12 skipped, 0 failed** (done 22:35 UTC)
- Pocket proofs: memory/qa/phaseMEM1/mem1_report.md (the build test alone 3/3; peaks 6,375 / 6,474 / 6,506 MB; inherited-env run + mutation demo), memory/qa/phaseURL1/url1_report.md (8 unit tests, 113 targeted + static passed, twins, the preview check).
- merge_check: rc 0: `health ok db ok build dbb6ff9c HEAD dbb6ff9c MATCH`, `openapi 200`, `SERVED == FRESH` (main.846fb09c.js; the frontend is unchanged in this release), `Expo preview 200`, isolation proof 428 GET routes 100 % coverage, Leaks 0, 5xx 0, `FRONTEND == HEAD`.
- Preview after the release: health 200, version 12.2.2, build dbb6ff9c, startup done; web 200; /api/openapi.json 200; Expo 200.
  - Storage: `[3SB] site verified`, switch-on True.
  - JRN-1143 on the served code: `{preview}/api/docgen/shared/<fake token>` (the shape the reminder now builds) → **401 application/json, code LINK_INVALID**, never text/html.

## Declared limits (unchanged)
- The standalone rebuild gap (preview only) and company-wide customers stand as declared in 12.2.0.
- Q-1692's Plan (build-test peak ≤ 4,096 MB) is missed; its Must (< 6,656 MB) holds with ~150 MB to spare (MEM1 report).

## Off-box
- OB2 stamp **20261218T224534Z** (67 files, ref_count 211, newest_tag phase-release-12.2.2); restore-check rc 0: refs 211, refs_missing [], sha_bad [], local_refs_changed_since_upload 0. This note's stamp line is 1 docs commit past the stamp.
