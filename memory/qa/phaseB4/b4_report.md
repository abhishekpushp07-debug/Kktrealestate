# B4: automatic backup to Supabase (2026-11-30)

**Result: built and gated on preview. Ready for independent test.** Tag `phase-b4`, built on top of `phase-release-3`.
Evidence: `/root/kkt_qa_archive/phase-b4/`. Restore guide: `/app/memory/qa/phaseB4/restore_guide.md`.

## Facts re-verified before building
The requirement's Facts section matches the code (`services/backup_py.py`, `supa.py`):
- The nightly backup (02:30 IST) runs under the leader lease and writes a gzip BSON stream with a manifest and SHA-256. Copies are kept 30 days, and "Download backup now" is available.
- Copy 2 (Supabase) was a **single file**, skipped above the 50 MB per-file limit. That is why production never had a Supabase copy, while preview (about 20–30 MB) was verified every night.
- Pruning never removed the Supabase copies' `storage_ledger` rows. Fixed here.

## What was built
- **Parts (REQ-973/974):**
  - The Supabase copy is the same stream cut into `part-0001.part …`, each at most 45 MB (or the plan's per-file limit, if smaller), stored under `{env}/_backups/{date}/{rid}/` in the private `kkt-docs` bucket.
  - `manifest.json` lists each part's size and SHA-256, the whole stream's SHA-256, and the counts.
  - Uploads read from a seekable window of the temp file, so a part is never held in memory. Code: `services/backup_offsite.py`.
- **Verify (REQ-975):**
  - Every part is read back and checked on its own (size and SHA-256).
  - The whole stream's SHA-256 and the per-collection counts are checked against the counts streamed from the database.
  - The read-back manifest must match.
  - A failed or corrupt copy is deleted at once, so it never holds storage.
- **System Health (REQ-976/977/978/980a/980b):**
  - New line: "Supabase copy: <IST date time> · <size> · <N> parts · verified ✓".
  - Red "Supabase copy failed — <reason>", amber "Supabase copy skipped — storage x% full", and amber "Supabase storage x% full" from 75 %.
  - "Supabase keeps N days · plan 100 GB (set by SUPABASE_PLAN_GB) · x% used", amber when N < 7.
  - Freshness (Q-183) comes from the last **verified** copy, and turns stale after 26 h.
- **Retry (REQ-977):** if the Supabase copy fails while the Emergent copy is verified, the nightly job retries the Supabase copy alone, up to 3 times, 15 minutes apart. Each retry uses a fresh stream. The Emergent copy and its verdict are untouched.
- **Back up to Supabase now (REQ-981/982):**
  - The button needs `admin.data.backup`. It runs one backup to both stores and shows a progress bar with stages.
  - It writes a history row (`admin.backup.supabase_now`) and a backup_runs row.
  - Single-flight: one lock row across processes, and the button is refused while any backup is running. The refusal reads "A backup is already running" (409 `BACKUP_RUNNING`).
- **Private parts and signed links (REQ-986):** `GET /api/admin/backup/supabase/{id}/links` returns 10-minute signed links. It needs `admin.data.backup` and is recorded in History.
- **Restore (REQ-983/984):** `tools/restore_supabase.py` restores without the app or its host proof. It reads from Supabase only and refuses an existing target database. It checks each part, the whole stream and the counts. Plain steps are in `restore_guide.md`.
- **Speed and memory (REQ-985, Q-185/186):** the CPU-heavy steps run in a **child process** (`services/backup_child.py`), with the same code and the same bytes. These are the dump and the frame counting for both read-back checks. The dump also pauses 10 ms after every 500 records (`BACKUP_DUMP_PAUSE_MS`). The app's request threads never wait on a backup.
- **Unchanged (REQ-987):** the Emergent copy, its format, verification and 30-day prune, "Download backup now", the nightly schedule and the leader lease.

## Deviations (orchestrator decisions, 2026-11-30)
- **REQ-978/979/980 → REQ-980a, adaptive retention.**
  - Before a new copy, if it would push Supabase use above 75 %, the oldest verified copies are deleted first. Only copies older than the newest verified one are deleted, and at least 2 verified copies are always kept.
  - A night is never skipped for retention reasons. The 90 % skip happens only when the plan is still above 90 % after that pruning, which means customer files fill it.
  - The 30-day prune also needs a newer verified copy, and removes the matching `storage_ledger` rows.
- **REQ-980b, plan size.**
  - `SUPABASE_PLAN_GB` wins when set. Otherwise the default is 100 GB on production (Mumbai Pro) and 1 GB on preview. System Health names the source.
  - **Note:** preview's environment has `SUPABASE_PLAN_GB=100` set (a stored secret, not in `.env`), so preview shows "plan 100 GB (set by SUPABASE_PLAN_GB)". The orchestrator said to treat preview as 1 GB; that needs this secret removed or set to 1. I have not changed it.
- **Not asked for but required to meet Q-185:**
  - The backup's CPU work moved to a child process.
  - The dump pauses between batches. Its bytes are identical; the Q-96 restores and the harness agree.

## Gates
| Check | Result |
|---|---|
| B4 tests (`tests/test_b4_backup.py`, 13) + 3V-A/3V-D r1 backup tests | all pass. Covered: split, 45 MB/file-limit rule, corrupt part named ("part 2 of N SHA-256 differs") and removed, bad key loud, 80 % amber / 92 % skipped, retry within the hour, adaptive prune (oldest first, ≥ 2 verified, never the newest), 30-day prune only with a newer verified copy, plan defaults (100 prod / 1 preview / env wins), Q-187 own folder (preview↔prod both refused; dormant production on preview keys; the lab store writes only `preview/` of the preview project), Q-183 freshness from verified copies, Back up now single-flight + progress + 403 for sales + links + `/admin/ops` offsite block. |
| Fault tests (bad key, corrupt part, 80 %/92 %, tiny 0.25 MB parts) | Run in memory (`MemStore`). They never reach any Supabase project and leave nothing behind. |
| Harness vs `phase-release-3` (384 responses) | **0 differences**, 0 added fields, 8 order-only lists |
| FIN golden (396 responses) | **0 differences**, 0 added fields, 29 order-only lists |
| Full suite, ordinary mode | shard 1: 450 passed + 1 failed (`test_no_source_line_over_160_chars`, two lines in the lab tool `b4_speed.py`; fixed in `9f30921`, the gate test now passes, and the replica-set shard 1 that ran after the fix passed 451) · shard 2: 331 passed · shard 3: **only the historical F5 fails** (411 passed) · shard 4: 305 passed. Q-96 **IDENTICAL**. |
| Full suite, replica-set mode | 451 · 331 · **only F5** (411) · 307 passed. Q-96 **IDENTICAL**. The pod restarted once during this run; the gate resumed and completed. |
| Q-184 restore drill, preview data (static snapshot), real Supabase, 5 MB parts | 31.6 MB → **7 parts**. Every part, the whole stream and the counts OK. 108,538 records restored. 0 collection counts differ. **Q-96 source == restored**. Drill objects deleted and scratch database dropped. |
| Q-184 restore drill, kkt_volume copy (1,500 bookings), real Supabase, 45 MB parts | 40.4 MB → 1 part, all OK. 427,204 records restored. 0 counts differ. **Q-96 source == restored**. Cleaned up. |
| Real preview "Back up to Supabase now" (app-made copy) | Verified in both stores, 31.3 MB, 1 part, progress reached "Done 100". Restored by the tool: 108,041 records, 103 collections, counts equal the manifest. Second press during the run → 409 "A backup is already running". |
| Q-185 speed during backup (volume copy, 400 trials each, same pacing) | Home bundle p95 11.1 → 11.1 ms (+0.0 %) · booking 11.5 → 11.8 (+2.6 %) · Powerful FIN-1 11.3 → 11.3 (+0.0 %). **Worst +2.6 %** (Must ≤ 30, Plan ≤ 10). The first measurements, with the dump running in a thread and unequal pacing, showed +47…128 % p95. That led to the child process. |
| Q-186 memory | Backend worker +5 MB at peak. Backup child process peaks at 83 MB. Restore tool peaks at 223 MB on preview data and 104 MB on the volume copy. Must ≤ 400 MB. |
| OpenAPI | regenerated (637 paths). Route permissions and the permission matrix regenerated (451 routes, 0 unmapped). Error code `BACKUP_RUNNING` registered. |
| CI | **CI BUILD CLEAN** |
| Served = fresh | `HEAD 9f30921 · served main.1494a3a3.js · fresh main.1494a3a3.js` → **SERVED == FRESH** |

## Files
- **New:**
  - `backend/services/backup_offsite.py`, `backend/services/backup_child.py`
  - `backend/tools/backup_store.py`, `backend/tools/restore_supabase.py`
  - `backend/tools/lab/b4_drill.py`, `b4_drills.sh`, `b4_speed.py`, `b4_gate.sh`
  - `backend/tests/test_b4_backup.py`
  - `frontend/src/components/common/SupabaseBackup.jsx`
- **Changed:**
  - `backend/services/backup_py.py`: the Supabase block delegates to `backup_offsite`; progress; child-process dump and count; Supabase-only retry; Back up now.
  - `backend/supa.py`: `plan_gb()` defaults.
  - `backend/routers/admin.py`: two routes.
  - `backend/routers/ops.py`: the `offsite` block.
  - `backend/errors.py`
  - `frontend/.../SystemHealth.jsx`, `NightlyBackup.jsx`: "skipped" state.
  - `tests/test_phase3v_a.py`: the old single-file rule is replaced.
  - `tools/lab/r3_speed_ab.py`: `main` guard.
- **Generated:** `docs/openapi/v1.json`, `route_perms*`, `security/permission_matrix.json`.

## After Republish (production)
- System Health should show "plan 100 GB (default for production)", unless live sets `SUPABASE_PLAN_GB`.
- Within a night it should show "Supabase copy: … · N parts · verified ✓". Production's backup is larger than 45 MB, so expect N ≥ 2.
- "Supabase keeps N days" will be amber until 7 nights have run. That is expected.
