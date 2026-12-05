# 3V-A: Python nightly backup with two verified copies (REQ-735…741)

Base: phase-3v-c plus the C follow-up a030360. Commit 2755f8a.

## What it does
- `services/backup_py.py` streams every business collection into one gzip stream of BSON frames `{c, d}`, batches of 500.
  - It skips the same tables as the JSON export: refresh_tokens, idempotency_keys, login_events and the backup tables.
  - The temp file goes to /tmp, never the app folder or the DB (REQ-741).
  - The manifest holds per-collection counts, per-collection DB counts taken just before each collection's stream (any difference is listed as `db_drift`), the SHA-256, the size, the DB, the env and the time.
- Copy 1 (always) goes to Emergent object storage at `kkt-erp/backups/{env}/{IST date}/{id}.bson.gz` plus `.manifest.json`. This is the STAY path, so it is private and never routed to Supabase.
- Copy 2 goes to Supabase `kkt-docs` at `{env}/_backups/{date}/`, only when routing is on.
  - It is skipped and shown amber above 80 % of the Supabase plan, or when the file is above the plan's per-file limit (50 MB on the free plan).
  - `application/gzip` and `application/json` were added to the kkt-docs MIME list for this.
- Each copy is streamed back and checked: SHA-256, and frame counts equal to the manifest. The backup counts as verified only when copy 1 checks out. Copy 2 has its own line.
- Schedule:
  - The leader nightly loop now starts `backup_py.nightly()` in place of the mongodump `BACKUP` job (REQ-740 + root decision 2). `tools/backup.py` stays for manual preview use.
  - A `locks` row `backup:<IST date>` (unique name) means a second app copy, or a restart, skips that night.
  - A failed night retries 3 times, 15 minutes apart, so within the hour (REQ-737).
  - Afterwards `prune()` deletes both copies older than 30 days, listed from `backup_runs`, never by walking a bucket.
- Download backup now (REQ-738, `admin.data.backup`):
  - POST `/api/admin/backup/now` starts a run (audit `admin.backup.start`), and the screen polls GET `/now/{id}`.
  - Once the run is verified, it returns a signed 15-minute link `/api/admin/backup/dl/{id}` and writes `admin.backup.download`.
  - The run happens in the background, so a large live DB doesn't hit the 60 s request limit.
- System Health, in the Backup panel:
  - "Last backup: <date time> · <size> · verified ✓", or "Backup failed — <reason>" in red;
  - one line per copy;
  - the Download backup now button.
  - Staleness now counts the newer of the old export and the new backup.
- The old JSON zip button in Settings is now labelled "Export (JSON)". Its behaviour is unchanged.
- Restore drill: `tools/restore_drill_py.py` loads the latest verified copy 1 into a scratch DB, compares counts with the manifest and Q-96 with the source, then drops the scratch DB. Guide: `memory/qa/phase3v/restore_guide.md`.

## Files
- `backend/services/backup_py.py`
- `backend/routers/admin.py`
- `backend/routers/ops.py`
- `backend/server.py`
- `backend/services/job_runs.py`
- `backend/supa.py`
- `backend/tools/restore_drill_py.py`
- `backend/tests/test_phase3v_a.py`
- `backend/tests/test_phase3v_c.py`
- `backend/tests/test_permission_matrix.py`
- `backend/tests/test_phase_4.py`
- `backend/docs/openapi/v1.json`
- `backend/security/permission_matrix.json`
- `frontend/src/components/common/NightlyBackup.jsx`
- `frontend/src/components/common/SystemHealth.jsx`
- `frontend/src/pages/Settings.jsx`

## Proof on preview
- Download backup now, run 66e004eff7e5: 14.1 MB, 63,734 documents. Copy 1 verified ✓, copy 2 (Supabase kkt-docs preview/_backups/) verified ✓.
- The signed link downloaded 14,812,752 bytes with SHA-256 equal to the manifest. A bad signature gives 403.
- Restore drill: 97 collections, 63,734 documents, 0 count mismatches, Q-96 identical, scratch DB dropped.
- Screenshot: test_reports/shots_3v/nightly_backup.jpeg.

## Tests (test_phase3v_a.py)
- The run is verified, the counts are consistent with the DB, and excluded tables are absent.
- The link streams the same SHA-256 and frame total, writes the audit entry, and refuses a bad signature with 403.
- A user without `admin.data.backup` is refused.
- The temp file is never under /app.
- The second-copy rules: off, amber above 80 %, write at 80 %, amber above the file limit.
- One run per night across two copies, with retries: 3 attempts, then the second copy skips.
- 30-day prune of both copies, keeping the young run.

## Gates
Recorded in memory/qa/phase3v/a2, with the replica-set rerun in a3.
- S8: 302 compared, 0 differences, 0 added fields, 3 order-only. Tie-out 0 failed. Oldmodel 8/8. CI BUILD CLEAN.
- Standalone full suite: 1286 passed, 2 failed, 13 skipped.
  - test_f5: the baseline.
  - test_round3 media_migration: a parallel flake, seen in every standalone run since the 3T final. It passes alone. 3V does not touch it.
- Replica-set full suite (a3, rerun after a pod restart cut the a2 run at 94 % around 04:01): 1289 passed, 1 failed (test_f5 only), 11 skipped. Q-96 IDENTICAL.
