# Phase 3V-D r1 report: tester iteration 39 fixes

Base for the golden comparison: `phase-3v-d` (`d3c8a9b`). Gate outputs are in `memory/qa/phase3v/d_r1/`.

## 1. HEIC photos (MAJOR)
- HEIC is detected by magic bytes (`heic.is_heic`, `ftyp` + heic/heix/hevc/mif1… brands). Phones and desktop pickers often send no HEIC content type, so the type is not trusted.
- **Construction strip** (`POST /blocks/{id}/milestones/{n}/photos`) accepts HEIC within the same 10 MB limit.
  - The original is stored as `image/heic`.
  - A 1,600 px JPEG is stored beside it as `display_key`.
  - `/api/photos/{id}/img` without a size, and the public website photo, serve the JPEG. Sized thumbs are WebP made from the HEIC.
  - `display_key` is never sent to the browser.
- **Project photos and cover** accept HEIC within the same 15 MB limit.
  - The original is kept (no re-encode) and a 2,048 px JPEG `display_key` is stored.
  - `/public/project-photo` and `/public/project-cover` serve the JPEG (`cover_display_key`).
- **Stage gallery** (resumable `/uploads`, both Supabase and Emergent):
  - JPEG `thumb` (320 px) and `display` (1,600 px) variants are made.
  - `present()` reports a HEIC with a display variant as `is_image: true`, with `medium`/`large` falling back to `display`, so FileGallery shows the JPEG.
- Thumbnails (`services/thumbs.make_variant`) register the HEIF opener, so WebP thumbs work for HEIC as well.
- Client:
  - `SURFACES.construction` and `SURFACES.projectPhoto` include HEIC;
  - the photo inputs use `accept="image/*,.heic,.heif"`, and so does the resumable default.
- **CMS stays without HEIC (decision).** CMS media are website assets served straight to any browser, so the stored file itself must open everywhere. HEIC only opens via a display copy, and it is not a phone-capture surface.
- Browser check on the preview, desktop 1920 and 390 px, construction strip with `site_photo.heic`:
  - "Photos uploaded" appeared, and the tile shows the image (naturalWidth 480);
  - `/img` returned `image/jpeg` and `size=thumb` returned `image/webp`;
  - both check photos were then removed with their objects (audited `tester.residue_purged`).

## 2. Supabase "dormancy" (IMPORTANT, live risk)
**What it protected against (D4).** A forked or copied app carries the same `.env`, including the live Supabase keys and the same `ERP_PUBLIC_URL`. Neither the env nor the copied database can prove which process is the real deployment. So routing stayed off until an authenticated staff request arrived on `ERP_PUBLIC_URL`'s own host. Until then a fork could never write, delete or migrate live files. The cost was the one the tester found: after every restart, scale-up or cold start, files returned 502 and the backup skipped copy 2 until staff traffic arrived.

**What it is now: a host proof without waiting.** `supa.self_verify_sync`:
- puts a one-time nonce into the process's own database;
- calls `GET {ERP_PUBLIC_URL}/api/health/host-proof?n=…`, which answers only "is this nonce in my database";
- live copies share the live database, so the answer is yes and routing comes on, with no request needed;
- a fork has its own copied database and asks the real site, which never saw the fork's nonce, so the answer is no;
- attempts are shared and a failure is retried at most every 10 s;
- the older staff-request proof still works too.

Where it runs:
- **Start-up:** the `_supabase_buckets` loop runs the proof itself. Preview restart log: "site verified by host proof: flat-ledger-11--18pq6xp9.preview.emergentagent.com reaches this deployment", then switch-on, before any request.
- **File requests:** `supa.req` / `req_sync` wake in-line (one bounded proof, about 5 s) instead of failing, so there is no 502 just for dormancy. A fork still gets `Unavailable`.
- **Background jobs:** the nightly backup (`secondary_plan`), the media integrity/orphan job and Test storage call `media.ensure_routing()`. That is the same proof plus the bucket check, one shared attempt, at most 8 s.

The D1 protection (live process still holding preview keys) is unchanged.

Prod-simulation tests in `tests/test_phase3v_d_r1.py`, using the real-host code path via `KKT_SUPABASE_ASSUME_REAL=1`, test backends only:
- A fresh backend on :8013 (own process, never requested): the first request is a portal document open, which returns 200 with the exact bytes.
- A fresh process with no HTTP request at all runs the backup: verified, copy 2 `ok`, host_ok True.
- A fork (own copied DB, same `.env`) gets routing False and host_ok False. `supa.req` is refused. Fake-Supabase write counters are unchanged.
- `/api/health/host-proof` answers `ok: true` only for a nonce in its own DB. It is public, so it was added to the permission matrix as `<public>`, and it is left out of the OpenAPI schema.

## 3. Old archives inside /app
- Moved 20 files from `/app/backups` to `/root/kkt_db_backups/`. All were kept and `/app/backups` was removed. That directory is 726 MB, including older archives already there.
- `tools/backup.py` now defaults `BACKUP_DIR` to `/root/kkt_db_backups`, and so do the server's disk-usage lines.
- **What made yesterday's 19:00 UTC archive:** the demo refresh (`demo_refresh._rebuild`, 00:30 IST = 19:00 UTC) ran `tools.backup.backup_job`, which is mongodump.
  - It now uses `backup_py.run("before demo refresh")`, the Python backup with two copies.
  - Manual Start fresh used mongodump too; it now uses `backup_py.run("before start fresh")`.
  - No scheduled or route code calls `run_backup` / mongodump now. `tools/backup.py` is manual-only.
- **Tonight's check (after 19:00 UTC):**
  - `ls /root/kkt_db_backups | grep $(date -u +%Y%m%d)T19` should be empty;
  - `test -d /app/backups` should be false;
  - `db.backup_runs.find({why: "before demo refresh"})` should show tonight's run.

## 4. Cleanup
`purge_tester` was run (audited). It removed 7 `tscheck 3v…` customers (CUST-2627-8007…8013, including 9d42d057 'tscheck 3v browser docs') and 14 tester views. After it:
- 8 documents of those customers were removed, plus my D browser-check document (cbe98381);
- HEIC stage file 6b0c535f was removed, plus 4 soft-deleted tester copies with the same content and their 3 upload rows;
- every stored object no remaining record points at was discarded (both Supabase objects with their variants);
- one Emergent object (a customer jpg) could not be deleted because the gateway answers 405; it is listed by the nightly files-without-record report;
- no `tscheck` customers are left.

## Gates (r1, on `ae755ba` + the two test-only fixes below)
| Gate | Result |
|---|---|
| S8 golden vs `d3c8a9b` | 302 responses, 0 differences, 0 added fields |
| Tie-out | 0 failed |
| oldmodel | 8/8 |
| Q-96 (main gates and RS step) | IDENTICAL both times |
| CI build | CLEAN |
| Standalone suite | 1303 passed, 13 skipped, 3 failed (the known one plus the two below, both fixed) |
| Replica-set suite (own step) | 1308 passed, 10 skipped, 1 failed: the known `test_phase3f_engine::test_f5_project_statement_needs_project` |
| Peak memory (cgroup) | total 8191 MB, anon 7533 MB, oom_kill 0 |

The two extra standalone failures, both fixed in tests only:
- `test_static_gates` F841: an unused variable in the new r1 test.
- `test_phase3h_reports::test_bills_vs_collection_default_equals_customer_status`: the two reports compared are read one after the other, and the other worker raised a ₹4,00,000 bill in between.
  - It passed alone 3/3 and passed in the RS run.
  - It is now `load_sensitive` (exclusive) for test isolation only. No app change.
- After the fixes: `test_phase3h_reports`, `test_static_gates` and `test_format_gate` give 17 passed; the r1, D, A, start-fresh, demo-refresh, leak-scan and permission-matrix set gives 51 passed.

## Retest notes (surfaces not exercised yet)
- **KYC slot:**
  - Booking → Customer KYC (Aadhaar / PAN slots).
  - Accepts PDF/JPG/PNG/HEIC up to 10 MB.
  - `site_photo.heic` gets a JPEG display version.
  - `oversize_22mb.pdf` gives "This file is 22 MB. The limit here is 10 MB."
- **Agreement card:**
  - Booking → Agreement → the "Upload" buttons (`agreement-upload-agreement` / `agreement-upload-registration`).
  - Use any booking whose agreement isn't Signed (open the card from the booking page).
- **Project photos and cover:**
  - Projects → a project → Photos (`ProjectPhotos`). Upload `site_photo.heic`.
  - The tile and the public cover show the JPEG.
  - Delete the photo afterwards.
- **Company logo:** Settings → Company → Logo. JPG/PNG/WEBP; HEIC gets the type message.
- **Staff service-request attachments:** Service requests → a request → reply with an attachment (resumable).
- **Portal service-request attachments:**
  - The portal UI is the separate Expo app, so use the API.
  - `POST /api/portal/service-requests` (multipart: booking_id, category, subject, description, priority, files[]) after `POST /api/portal/auth/login {"phone":"9431023456","password":"Buyer@12345"}`.
  - A `.txt` among the files gives 422, and nothing is stored for that message.
- **CMS:** Website → Media. JPG/PNG/WEBP/SVG/ICO/PDF up to 15 MB; HEIC is refused with the type message (decision above).
- **Dropped connection:** same as D (`page.route(...).abort("connectionreset")` on the first call).
- **Seed:** no new seed is needed; the D seed (`sales.sgh@kkt.in`, GGV document) is still in place.

## Files
- `backend/supa.py`
- `backend/server.py`
- `backend/services/heic.py`
- `backend/services/thumbs.py`
- `backend/services/media.py`
- `backend/services/backup_py.py`
- `backend/services/storage_test.py`
- `backend/routers/files.py`
- `backend/routers/support.py`
- `backend/routers/projects.py`
- `backend/routers/public.py`
- `backend/routers/demo_refresh.py`
- `backend/routers/admin.py`
- `backend/tools/backup.py`
- `backend/security/permission_matrix.json`
- `backend/tests/test_phase3v_d_r1.py`
- `backend/tests/test_permission_matrix.py`
- `backend/tests/test_phase3h_reports.py`
- `frontend/src/lib/upload.js`
- `frontend/src/components/common/ConstructionPhotos.jsx`
- `frontend/src/components/project/ProjectPhotos.jsx`
- `frontend/src/components/common/ResumableUpload.jsx`
