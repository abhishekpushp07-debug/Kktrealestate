# Restore guide: Python backup (3V-A, REQ-739)

The backup is one file, `<id>.bson.gz`. It is a gzip stream of BSON frames `{"c": <collection>, "d": <document>}`, with a `<id>.manifest.json` beside it. The manifest holds per-collection counts, the SHA-256, the DB name, the environment and the time.

## Where the copies are
1. **Copy 1 (always):** Emergent object storage, `kkt-erp/backups/<env>/<YYYY-MM-DD>/<id>.bson.gz`.
2. **Copy 2 (when Supabase routing is on):** the private bucket `kkt-docs`, at `<env>/_backups/<YYYY-MM-DD>/<id>.bson.gz`.
   - It is skipped (shown amber) when Supabase is above 80 % of the plan, or the file is above the plan's per-file limit.
3. Both copies are kept 30 days. The list of runs is the `backup_runs` collection, and System Health shows the latest.

## Get a backup file
- **Owner:** System Health → **Download backup now**. This makes a fresh backup, checks both copies, then gives a 15-minute link. The download writes an `admin.backup.download` audit entry.
- **Preview operator:** `python tools/restore_drill_py.py` downloads the latest verified copy 1 by itself.

## Check it before restoring
1. `sha256sum <id>.bson.gz` must equal `sha256` in the manifest.
2. Counting frames per collection must give the manifest's `counts`:

   ```
   python -c "import sys; sys.path.insert(0, 'backend'); from services.backup_py import frame_counts; print(frame_counts('<file>'))"
   ```

## Restore into a scratch database first (always)
1. Run `python tools/restore_drill_py.py --file <id>.bson.gz` (or no `--file` for the latest). It:
   - loads every frame into `kkt_restore_drill_<time>` with `insert_many` (batches of 500);
   - compares the per-collection counts with the manifest;
   - runs `tools/checksum_3p.py --stable` (Q-96) on the source and on the scratch DB, and requires them to be identical;
   - drops the scratch DB, whatever the result, and records `settings.last_restore_drill_py`.
2. Exit code 0 means counts and Q-96 match.

## Restoring for real (only with the Owner's written OK)
1. Stop the app (all copies), so nothing writes during the restore.
2. Restore into a NEW database name using the drill's `restore()` function. Never restore over the live DB.
3. Check the counts and Q-96 against the manifest. Run `tools/hub_tieout.py` and the tie-out on the new DB.
4. Point `DB_NAME` at the new database, start one copy, check System Health, then start the rest.
5. Keep the old database untouched until the Owner confirms.

## Last drill (preview, 2026-11-25)
- Backup 66e004eff7e5: 14.1 MB, 63,734 documents in 97 collections.
- Count mismatches: 0. Q-96 restored = source (identical). The scratch DB was dropped.
- The manual download returned 14,812,752 bytes. Its SHA-256 equals the manifest (0041a325…).
