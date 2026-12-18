# 3V-B: Test storage, storage facts and files pointing to the other environment (REQ-722…724, Q-121, Q-126)

Base: phase-3v-a (ee64a3a). Code commit df15156, plus artifact and format fixes.

## What it does
- `services/storage_test.run()` checks every store in parallel: app storage (Emergent), plus kkt-media, kkt-docs and kkt-kyc when Supabase routing is on.
  - Each check writes a 64-byte probe under `{env}/_healthcheck/` (on Emergent, under the private backups/ path), reads it back, compares the SHA-256, makes a signed link, and always deletes the probe (in `finally`).
  - Probe types: png for media and kyc, txt for docs, so each bucket's allowed-type list passes.
  - The probe is never left in the storage ledger, so no usage figure moves.
- A failing step is named in plain words, for example "kkt-kyc: could not read back — storage may be down", "file came back different", "could not make a link", "could not remove the test file".
- The result line, for example: "Storage OK · folder preview · app storage ✓ kkt-media ✓ kkt-docs ✓ kkt-kyc ✓ · 3026 ms". The last result is stored and shown again on reload.
- POST `/api/admin/ops/storage/test` needs admin.data.backup and the Owner or Super Admin role. It writes the audit entry `admin.storage.test`.
- "Files pointing to the other environment: N" (root's 3V-C follow-up):
  - It counts records whose Supabase key sits under the other environment's folder, across files, construction_photos, projects cover and documents.
  - The Owner gets a "show" list from GET `/api/admin/ops/storage/cross-env`, which also lists this process's cross reads (`supa.CROSS_READS`).
  - Preview shows 0.
- The System Health storage panel shows the existing storage facts (folder, connected, used of plan, per bucket and purpose, last integrity check) plus the Test storage button and the cross-env line.

## Root follow-ups in this pocket
- **round3 flake, real cause:** `test_phase3sb::test_switch_on_verifies_buckets_then_migrates` passes as soon as the migration reads "running". It releases `migration_lock` while the test backend's runner is still copying. That runner's report (`copied: 0`) then lands inside round3's window, where the test set `copied: 1`. This is isolation only, not an app bug.
  - Fix: `migration_lock` now waits for the server-side migration lease to be idle, on entry and on exit.
  - Result: round3 passed in both full runs below, standalone and replica set.
- **Backup download, end to end:**
  - Sales, Accounts and the Project Admin (no admin.data.backup) get 403 on start and on status.
  - The signed link: an expired one, one signed for another backup, and one with no signature all get 403.
  - The issued link lives 890–900 s. Test: `test_phase3v_a.py::test_backup_needs_permission`.
- **Memory:**
  - The container's real limit is the cgroup's **8 GB** (`/sys/fs/cgroup/memory.max`), not the 62 GB shown by /proc/meminfo.
  - The main mongod sizes its WiredTiger cache at 3.5 GB. The replica-set mongod uses 1 GB.
  - `tools/cgroup_peak.sh` samples memory.current and anon every 2 s.
  - Gates now use `tools/run_gates_3v_lowpar.sh` (-n 2, suites one after the other).

## Files
- `backend/services/storage_test.py`
- `backend/routers/ops.py`
- `backend/services/media.py`
- `backend/tests/test_phase3v_b.py`
- `backend/tests/test_phase3v_a.py`
- `backend/tests/conftest.py`
- `backend/tools/run_gates_3v_lowpar.sh`
- `backend/tools/cgroup_peak.sh`
- `backend/docs/openapi/v1.json`
- `backend/security/permission_matrix.json`
- `frontend/src/components/common/StorageTest.jsx`
- `frontend/src/components/common/SystemHealth.jsx`

## Proof on preview
- 3 API runs, all buckets ✓: 4282 / 3885 / 2990 ms.
- A warm run per bucket: app 405 ms, kkt-media 1601, kkt-docs 1968, kkt-kyc 1600 ms, so 1969 ms in total.
- Browser: click to result 3.17 s. Q-126 Must ≤ 5 s is met. The ≤ 2 s plan is met only when warm; the first run after a restart pays the Supabase connection set-up.
- The probe left 0 storage ledger rows.
- Screenshot: test_reports/shots_3v/storage_test.jpeg.

## Gates (memory/qa/phase3v/b, -n 2)
- S8: 302 compared, 0 differences, 0 added fields. Tie-out 0 failed. Oldmodel 8/8. Q-96 IDENTICAL. CI BUILD CLEAN.
- Standalone: 1288 passed, 4 failed.
  - test_f5: the baseline.
  - permission_matrix and openapi snapshot: the two new routes needed the artifacts regenerated.
  - prettier: StorageTest.jsx had not been formatted.
  - All fixed. A targeted rerun of all 6 affected files gave 53 passed standalone and 53 passed on the replica set.
- Replica set: 1293 passed, 1 failed (test_f5 only).
- Peak memory over both suites plus the CI build: total 8191 MB, which is the 8192 MB limit, file cache included. Anon (not reclaimable) peaked at 7044 MB, during the late part of the replica-set run. oom_kill 0.
- At that point the two mongods together held about 3.3 GB. The fake Supabase server holds every stored object in memory and grew to about 384 MB. So -n 2 still leaves only about 1.1 GB of headroom.
