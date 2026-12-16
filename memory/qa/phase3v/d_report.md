# Phase 3V-D report: no orphans, HEIC, plain messages, retry (REQ-728…732, Q-122)

Base for the golden comparison: `phase-3v-b` (`eacd88e`). Gate outputs are in `memory/qa/phase3v/d/`.

## What changed
- **REQ-728 (no orphans).** `storage.kept_if_saved(res…)` wraps every "save the record" step that comes after a stored file. If the save fails, the file and its usage-ledger row are removed and the error is raised again. Removal is skipped when the object was linked again (dedupe) or another record points at it (`media.in_use`).
  - Paths covered: documents, CMS media, project photos/cover, construction photos, server resumable upload (`/uploads/…/complete`, which also covers KYC, logo, agreement/registration and staff SR files), direct upload confirm (`/media/uploads/…/confirm`), and portal SR create and reply.
  - Portal attachments: if a later attachment in the same message is refused, the attachments already stored for that message are removed too.
  - Thumbnails for CMS and construction photos are now made after the record is saved, so a thumbnail can no longer outlive a failed save.
  - Emergent store: if the gateway answers 405 (it cannot delete), the object and its usage row stay, a warning is logged, and the nightly report lists it.
  - `media.in_use` now also counts `service_requests.thread.attachments`.
- **REQ-729 (files-without-record report).** The nightly `integrity_check` adds `without_record_count` and `without_record` (first 50). It lists ledger objects that no record, attachment, variant or in-flight upload points at. Backups, upload parts, generated copies, renditions and `_healthcheck` are excluded. It is read-only and deletes nothing. System Health shows the count in amber when it is above 0.
- **REQ-730 (HEIC).** `pillow_heif==1.9.0` is pinned (wheel install, no build) and imported lazily in `services/heic.py`.
  - The original HEIC is kept, and a 1,600 px JPEG `display` variant is put beside it, on both Supabase and Emergent.
  - Without the library: the app starts, the upload still works, `variants_state = original_only`, and the gap is logged once.
- **REQ-731 (messages before sending).** `lib/upload.js` `checkUpload(file, surface)` checks the type by magic bytes and the size against each surface's existing server limit. It is wired into Documents, CMS, project photos, construction photos, KYC slots, company logo and `ResumableUpload` (agreement/registration and staff SR files).
  - Messages are word for word, e.g. "This file is 22 MB. The limit here is 15 MB." and "Only PDF, JPG, PNG or WEBP can be added here."
  - The server checks are unchanged.
- **REQ-732 (retry).** `withRetry` retries network, 5xx, 408 and 429 errors 3 times (1 s / 3 s / 6 s) and shows "Uploading… retrying". When the retries run out it shows "Upload failed — nothing was saved. Try again." A 4xx answer is shown as it is.
- **Found by the leak-scan gate, fixed.** Staff `/api/service-requests` (list, detail, write responses) returned attachment `storage_key`. This was an old leak that showed up once the suite created SRs with attachments. Keys are now stripped; files still open through `/attachments/{idx}`.
- **Test-only (root).** `tools/fake_supabase.py` keeps buckets (`_buckets.json`) and objects on disk under `/tmp/kkt_fake_supabase`, and no longer wipes them on start (`KKT_FAKE_SUPABASE_FRESH=1` wipes on purpose). A restart was checked: 3 buckets and their objects were still there.
- **Gates (root).** The replica-set suite is its own step, `tools/run_gates_3v_rs.sh`, run after `run_gates_3v_lowpar.sh`. No CI build or other suite runs at the same time. The memory sampler now reads the container cgroup, not the host.

## Gates (D, final run on `c52f7ce`)
| Gate | Result |
|---|---|
| S8 golden vs `eacd88e` | 302 responses, 0 differences, 0 added fields, 8 order-only |
| Financial tie-out | 0 failed |
| oldmodel | 8/8 |
| Q-96 (main gates) | IDENTICAL |
| Q-96 (RS step) | IDENTICAL |
| CI build | CLEAN |
| Full suite, standalone (`-n 2`) | 1298 passed, 13 skipped, 1 failed: the known `test_phase3f_engine::test_f5_project_statement_needs_project` |
| Full suite, replica set (own step, `-n 2`, `KKT_TXN_STRICT=1`) | 1301 passed, 10 skipped, 1 failed: the same known failure |
| Peak memory (cgroup, sampled every 5 s over both steps) | total 8191 MB of 8192 MB (page cache included), anon 7146 MB, oom_kill 0 |

- The first D run found 3 new failures, all fixed before the final run:
  - ruff format and isort on new files;
  - the SR `storage_key` leak above.
- New tests in `tests/test_phase3v_d.py` (7, all pass):
  - Q-122: 20 forced record-save failures across 7 paths (direct confirm, documents, CMS, project photo, resumable, portal SR, construction). Result: 0 objects left, 0 records, 0 ledger rows. The same paths then succeed without the fault.
  - A refused later attachment removes the earlier one.
  - An Emergent object is removed on a failed save.
  - A linked or deduped object is never removed.
  - A planted stray object is listed and not deleted.
  - HEIC gets a JPEG display version and the original is kept.
  - Without pillow-heif the result is original only.
- Fault injection: `settings.test_fault_record_save = N` fails the next N saves. It is read only when `KKT_ROLE=test` (private test backend); the tests are `load_sensitive`, so exclusive.
- Browser check on the preview (booking → Documents):
  - wrong type gives "Only PDF, JPG, PNG or WEBP can be added here.";
  - a 22 MB PDF gives "This file is 22 MB. The limit here is 15 MB.";
  - with the first POST aborted (connection reset), "Uploading… retrying" shows, then "ok_photo.jpg uploaded" after 2 attempts;
  - the sample document was then deleted.

## For root
- **REQ-726 wording.** A user outside the project gets `404 "Project not found"` from `/documents` (the existing project-scope rule hides the record). It is not the "You don't have access to this file" text. I left it as it is, since it is stricter and existing tests rely on it. Say if you want the wording changed for documents.
- `/api/files…` already answers per 3V-C.

## Files
- `backend/storage.py`
- `backend/services/heic.py`
- `backend/services/media.py`
- `backend/routers/documents.py`
- `backend/routers/cms.py`
- `backend/routers/projects.py`
- `backend/routers/support.py`
- `backend/routers/portal.py`
- `backend/routers/files.py`
- `backend/routers/media.py`
- `backend/requirements.txt`
- `backend/tools/fake_supabase.py`
- `backend/tools/run_gates_3v_lowpar.sh`
- `backend/tools/run_gates_3v_rs.sh`
- `backend/tools/seed_3v_d.py`
- `backend/tests/test_phase3v_d.py`
- `frontend/src/lib/upload.js`
- `frontend/src/components/common/ResumableUpload.jsx`
- `frontend/src/components/common/DocumentsPanel.jsx`
- `frontend/src/components/common/ConstructionPhotos.jsx`
- `frontend/src/components/common/KycSlots.jsx`
- `frontend/src/components/common/SupabaseStorage.jsx`
- `frontend/src/components/project/ProjectPhotos.jsx`
- `frontend/src/pages/cms/CmsCollection.jsx`
- `frontend/src/pages/masters/Company.jsx`

## Tester seed facts (JRN-391…407, preview)
- **Logins.**
  - `admin@kkt.in`, `employee@kkt.in` (no permissions) and `sales.sgh@kkt.in` (Sales, limited to Shree Ganesh Heights).
  - Password: `DEMO_PASSWORD` (see `memory/test_credentials.md`).
  - Portal: phone `9431023456`.
- **Cross-project check.**
  - GGV-only file: document `cf3be1d4-6016-48f1-837d-1fab5cf6fded` on project Ganesh Green Villas (`2c3129d0-ec03-43e1-b25b-521e174e0755`).
  - As `sales.sgh@kkt.in`: `GET /api/documents/{id}/download` → 404, and the GGV documents list → 404.
  - As admin: 200.
  - Undo: `python tools/seed_3v_d.py --undo`.
- **Upload surfaces on the preview.**
  - Booking → Documents tab (also Customer 360 documents).
  - Customer/booking KYC slots.
  - Booking → Agreement card (agreement/registration papers).
  - Project → photos and cover.
  - Construction → milestone photos.
  - Settings → Company logo.
  - Service requests (staff attachments; portal create/reply).
  - Website CMS → media.
- **Sample files** (`/app/memory/qa/phase3v/samples/`):
  - HEIC: `site_photo.heic` (1200×900);
  - good photo: `ok_photo.jpg`;
  - oversize: `oversize_22mb.pdf` (22 MB, git-ignored, on the preview disk only);
  - wrong type: `wrong_type.pdf` (plain text named .pdf) and `notes.txt`.
- **Simulating a dropped connection.**
  - In Playwright, `page.route("**/api/documents", h)` where `h` calls `route.abort("connectionreset")` on the 1st call and `route.continue_()` after that. Expect "Uploading… retrying", then success.
  - To use up all retries, abort every call (4 attempts in about 10 s). Expect "Upload failed — nothing was saved. Try again." and no new row.
  - For signed or direct uploads, abort `**/media/uploads/*/confirm` the same way.
  - For a 12 MB upload, `context.set_offline(True)` during the upload, then `False`.
- **Files-without-record report.** Owner → System Health → "Test storage" / integrity line. The count appears after the nightly check, or `POST /api/media/integrity` (`admin.data.backup`).
