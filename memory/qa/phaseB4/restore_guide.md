# Restoring from the Supabase copy (B4)

Use this guide when the app's own backup store (Copy 1) is gone, or the database has to be rebuilt somewhere new. It works without the app running.

## What is in Supabase
- **Project:** production writes to its own Supabase project; preview writes to the preview project.
- **Bucket:** `kkt-docs`. It is private, so there are no public links.
- **One folder per backup:** `prod/_backups/<date>/<backup id>/`. Preview uses `preview/...`. Each folder holds:
  - `part-0001.part`, `part-0002.part`, … — the backup in pieces of up to 45 MB each.
  - `manifest.json` — the size and SHA-256 fingerprint of every part, the fingerprint of the whole backup, and the record count of every collection.
- **How long copies are kept:** up to 30 days. If storage gets tight, the oldest copies go first, but the newest 2 verified copies are always kept.
- **Where to see the latest copy:** System Health → "Supabase copy: <date time> · <size> · <N> parts · verified ✓".

## Before you start
1. Get a shell with Python and the app's code: the `backend` folder, with its requirements installed.
2. Set these values in that shell:
   - `MONGO_URL` — the database server you are restoring into.
   - `KKT_SUPABASE_URL` and `KKT_SUPABASE_KEY` — the URL and **service-role** key of the Supabase project that holds the copy. Production uses the production project.
3. Pick a **new** database name for the restore, for example `kkt_restored_2026_12_01`. The tool refuses to restore into a database that already exists, so a live database can never be overwritten.

## Restore (about 1–2 minutes per 100 MB)
4. From the `backend` folder, run one of these:
   - Newest production copy: `python tools/restore_supabase.py --env prod --into kkt_restored_2026_12_01`
   - One particular backup, using the id shown on System Health or in the folder name: `python tools/restore_supabase.py --env prod --run <backup id> --into kkt_restored_2026_12_01`
5. Watch the output. The tool:
   - names the backup it picked (id, time, size, number of parts, number of records);
   - downloads each part and prints `part k/N ok`;
   - checks that the reassembled backup's fingerprint matches the manifest;
   - loads every record and checks the count of every collection against the manifest.

   It ends with `restored … records in … collections into <name>; counts equal the manifest`.
6. **If it stops**, it prints the reason, for example "part 3 of 5 is damaged". Do **not** use that database. Drop it, then run step 4 again with `--run` pointing to the next-newest backup (open the `prod/_backups/` folders in the Supabase dashboard to see the ids).

## Check the result
7. Optional money check: `DB_NAME=<new name> python tools/checksum_3p.py` prints the bookings, demands, receipts, ledgers and plans checksum. It must equal the same command run against a known-good copy, if you have one.
8. To use the restored database, point the app's `DB_NAME` at it and restart. On production, do this together with the platform team.

## Without a shell (emergency)
- An Owner or Super Admin signed in to any working copy of the app can request 10-minute download links for a backup's parts and manifest. The call is `GET /api/admin/backup/supabase/<backup id>/links`; it needs the "data backup" power and is recorded in History.
- Download the parts in order and join them, for example `cat part-0001.part part-0002.part … > backup.bson.gz`. Compare the file's SHA-256 with `whole_sha256` in the manifest. Then give the file and these steps to an engineer.

## Proven
The restore drill ran on preview from real Supabase parts: preview data in 6 parts, and the 1,500-booking volume copy. Record counts and the money checksum came out equal to the source. See `/app/memory/qa/phaseB4/b4_report.md`.
