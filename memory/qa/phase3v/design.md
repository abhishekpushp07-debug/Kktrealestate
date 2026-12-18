# Phase 3V: design and test plan (draft, no app code changed)

Base: main 954c0f7 (phase-3t). Written while root's 3T tester runs. Nothing is restarted or edited.

## mongodump in production
- The preview image has `/usr/bin/mongodump` from the Debian package `mongodb-database-tools`, because this dev pod also runs a local mongod.
- I can't see the production image from here, and I may not log in to billpe.com or read its DB, so I can't prove it either way.
- `tools/backup.py` (the nightly `BACKUP` job) shells out to `mongodump`. On an image without the binary that job fails. Gap 8 already suspects this.
- Decision: per REQ-735, the new backup is Python-only (motor + `bson`, which ships with pymongo). The old mongodump path becomes a fallback that is never needed and is never called in production.

## Pockets (each pocket closes with the full gate set)

### 3V-A — Python backup to private object storage (REQ-735…741, Q-124/125)
- New `services/backup_py.py`:
  - Stream each business collection with `find({}, batch_size=500)`, using the same EXCLUDE list as `admin.create_backup`: refresh_tokens, idempotency_keys, login_events and the backup tables. Write `bson.encode(doc)` frames into a gzip stream in a temp file under `/tmp`. Never write to the app folder or the DB (REQ-741).
  - The manifest holds the per-collection counts, the SHA-256 of the archive, the DB name, the env and the app SHA.
  - Upload through the existing `storage._put_stream` / `supa.put` path to `{env}/backups/YYYY-MM-DD/<id>.bson.gz`, plus a `.manifest.json` next to it. It stays private, using a docs/backup bucket class that is always `STAY` (never public).
- Verify (REQ-736):
  - Read the object back with `supa.get` / the stream API and recompute the SHA-256.
  - Count the frames per collection against the manifest, and the manifest against `count_documents` taken at the start.
  - Writes made during the backup are tolerated: the start counts are taken inside the same pass with `estimated → exact` on each collection just before its stream, so they are recorded per collection.
  - Store the result in `settings.backup_status` ({at, size, verified, reason}).
- Schedule:
  - Nightly run inside the existing leader nightly loop (`run_as_leader`), replacing the mongodump call.
  - A `locks` row `backup:<IST date>` (unique insert) guarantees one per night even across two copies (REQ-740). This is in addition to the leader lease.
- Failure (REQ-737): `backup_status.verified=false`, reason saved and shown in red. A retry is scheduled using the existing 15-min job tick, at most 3 retries, within the hour.
- Retention: delete backup objects older than 30 days, listed from the storage ledger (purpose=backup), never by walking the bucket.
- "Download backup now" (REQ-738):
  - `POST /api/admin/backup/now` needs `admin.data.backup`. It makes a fresh verified backup, then returns a signed expiring link (the 15-min token as today) and writes an `admin.backup.download` audit entry.
  - The existing JSON-zip `POST /api/admin/backup` stays as it is (golden rule), and gets the label "Export (JSON)".
- Restore drill (REQ-739):
  - `tools/restore_drill_py.py` loads the latest archive into a scratch DB with `insert_many` of the decoded frames.
  - It compares counts and the Q-96 stable checksum (`tools/checksum_3p.py --stable`) with the source, then drops the scratch DB.
  - It writes `/app/memory/qa/phase3v/restore_guide.md`.

### 3V-B — Test storage and storage facts (REQ-722…724, Q-121/126)
- `POST /api/ops/storage/test` (Owner or Super Admin). It runs the 5 steps per bucket in parallel (`asyncio.gather`) and reports every step with timing.
  - The probe path is `{env}/_healthcheck/<uuid>.txt`, 64 bytes.
  - A `finally` block deletes the probe, so none is left behind (REQ-723).
  - It doesn't write to the storage ledger, so no usage figure moves.
- Plain-words map per step: write → "could not write", read → "could not read back — storage may be down", hash → "file came back different", sign → "could not make a link", delete → "could not remove the test file".
- `GET /api/ops/file-storage` is extended (additive fields only). It shows provider, folder, connected status, used and limit per bucket (it already has `by_bucket`), the last integrity check (`media.integrity_check` result) and `backup_status`.
- System Health Storage card:
  - a "Test storage" button with its result line;
  - a "Last backup … verified ✓" or red line;
  - a "Download backup now" button that only shows with `admin.data.backup`.

### 3V-C — Privacy and folders (REQ-725…727, Q-123, REQ-743)
- New `services/file_access.can_view(user, f)`:
  - It resolves the parent record from `entity_type/entity_id`: project, block, flat, customer, booking, co_applicant, service_request, cms, company, construction_update.
  - It reuses the parent screen's rule: `ensure_project_access` for project-scoped parents, the customer/booking scope helpers used by those routers, and company-only for company and CMS.
  - KYC keeps `kyc.reveal`.
- The rule is applied in `/files/{id}`, `/files/{id}/url`, the download (signed links are only minted after can_view), the variants and `documents` download. A refusal is a 403 "You don't have access to this file" and writes nothing.
- Risk (REQ-743): a parent kind I don't map would block rightful viewers.
  - Mitigation: unknown or legacy parent kinds fall back to today's company check, are logged once, and are listed in the test.
  - A matrix test opens every file kind in the preview DB as each role with view permission.
- `supa.own_folder` becomes two-way: prod refuses `preview/`, preview refuses `prod/`. Tests cover both directions (JRN-399).

### 3V-D — No orphans, HEIC, messages, retry (REQ-728…732, Q-122)
- Documents and every direct-upload path: wrap "store, then insert". On insert failure, `supa.delete` the object and the ledger row, then re-raise.
  - The paths are documents, KYC, project photos/cover, construction photos, logo, SR attachments (staff/portal), CMS and agreement/registration.
  - For the signed-upload flow (`uploads` → confirm), `cleanup_orphans` already handles it; the confirm path gets the same compensation.
- Files-without-record report (REQ-729): the nightly `integrity_check` adds a read-only list. These are ledger objects whose key is in no `files`/`documents`/variant pointer, excluding backups and `_healthcheck`. Nothing is ever deleted.
- HEIC (REQ-730): keep the original and add a JPEG `display` variant via `pillow-heif` (a pip add; to confirm with root, since it changes requirements.txt). Without the library the variant is skipped and an "original only" note is shown.
- Messages (REQ-731): one client-side `checkUpload(file, surface)` (type by magic bytes + size, using each surface's existing limits) gives the plain messages. The server keeps its own checks unchanged.
- Retry (REQ-732): the shared upload helper retries 3× with backoff on network/5xx, shows "Uploading… retrying", then "Upload failed — nothing was saved. Try again."

## Test plan
- Unit/API (fake_supabase / fake_storage, already in conftest):
  - round-trip OK × 30 runs (Q-121);
  - per-step fault injection × 3 buckets, with probe-deletion asserted (JRN-392);
  - two-way folder guard (JRN-399);
  - can_view matrix: file kind × role × in-scope / out-of-scope, 0 leaks (Q-123); every rightful role opens (REQ-743);
  - forced insert failure × 20 across the paths, 0 objects left (Q-122, JRN-397);
  - planted stray object listed, not deleted (JRN-401);
  - HEIC fixture gets a JPEG variant (JRN-400).
- Backup:
  - the job makes one archive with a manifest; the read-back verify works;
  - the status line; 30-day pruning with fake dates;
  - an upload failure gives the red line and a scheduled retry (JRN-403);
  - two backend copies on the lab ports at the nightly time make exactly 1 backup (JRN-406);
  - "Download backup now" gives a link, writes an audit entry, and returns 403 without `admin.data.backup` (JRN-404);
  - no subprocess call at all (monkeypatch `subprocess` to raise).
- Restore drill on the preview: counts and Q-96 equal the source, the scratch DB is dropped, and the guide is written (JRN-405, Q-125).
- Browser (testing agent): JRN-391/393/394/395/396/398/404 on the preview. The 12 MB flaky upload is done with Playwright offline toggling.
- Golden rule per pocket:
  - harness 0 differences (additive fields only on file-storage);
  - tie-out 0; oldmodel 8/8; Q-96 identical;
  - both suite modes with 0 new failures;
  - ci_build_check; deployment check.

## Order and size
1. 3V-C, privacy and folders (most risk to rightful viewers; matrix test first).
2. 3V-A, backup (largest owner value, independent of the UI).
3. 3V-B, Test storage and the Health card.
4. 3V-D, orphans, HEIC, messages and retry.

Each pocket is small and tagged `phase-3v-a`…`d`. Republish candidates after 3V-A+B and after C+D.

## Questions for root
1. Is `pillow-heif` OK as a new dependency for REQ-730?
2. Should the old mongodump `BACKUP` job be retired once 3V-A is verified, or kept off but present?
3. Backup bucket: reuse the private `kkt-docs` bucket under `{env}/backups/`, or create a 4th private bucket `kkt-backups`? `kkt-docs` needs no new bucket on live.
