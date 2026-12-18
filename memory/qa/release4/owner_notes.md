# Release 4: what's new

**Your backups now also go to Supabase, and on production this is the first time.**
Every night the app already makes one backup into its own storage. From this release it also puts a second copy into your Supabase project:
- **Split into pieces:** the copy is cut into pieces of up to 45 MB each, so a big backup still fits.
- **Checked:** every piece is read back and checked, and so is the whole backup.
- **Private:** nobody can download it without a short-lived link, and only you or a Super Admin can get one.

## What to look for on System Health (Settings → System Health → Backup)
- **First, after publishing:**
  - Look for **"Supabase keeps 0 days · plan 100 GB (…)"**. The plan size should read 100 GB, matching your Mumbai Pro plan.
  - If you don't want to wait until tonight, press **"Back up to Supabase now"**. A progress bar shows the stages; it takes a few minutes.
- **Next morning, and any time after:**
  - The good line is green: **"Supabase copy: <date, time IST> · <size> · <N> parts · verified ✓"**. Production's backup is bigger than 45 MB, so expect 2 or more parts.
  - "Supabase keeps N days" stays **amber for the first week**, until 7 nights of copies exist. That is expected.
- **If something is wrong:**
  - **Red "Supabase copy failed — …":** the app retries up to 3 times within the hour by itself. If it is still red the next morning, tell me. Your normal backup still counts for that night.
  - **Amber "Supabase storage x% full":** storage is getting full. The app deletes the oldest backup copies first, but always keeps at least 2 good ones.
  - **Amber "Supabase copy skipped — storage x% full":** customer files have filled the plan. Tell me.

## Nothing else changes
"Download backup now", the nightly time, and everything outside backups work exactly as before. If you ever need to restore from Supabase, there is a step-by-step guide (`restore_guide.md`) for whoever helps you.
