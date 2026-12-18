# Phase OB: Off-box code backup to Supabase (tool only)

- Version: phase-ob (branch `ob` from phase-release-8; tools + docs only; merged into main only in the R9 batch)
- Owner 2026-12-09, after the 2nd pod restart: "Supabase hai na tumko? Fir wha bhejo."

## Goal
Every code backup (the git bundle with all branches and tags, the forkpack and the restore guides) lives today only on this machine, in /root/gr and /app/memory/forkpack. A fork or a machine change could take them. OB copies them to the app's existing Supabase (the **preview/test slot** project) after every tag. It also proves that a full restore from Supabase alone works. **No application file changes.** No business data or test-copy data is sent.

## Decisions (orchestrator; the owner gave full authority)
- **What goes:**
  - /root/gr/kkt_branches.bundle;
  - /app/memory/forkpack/* (with SHA256SUMS);
  - the HANDOFF_*.md and the pocket steps.md files;
  - a manifest (file, size, sha256, heads/tags list, time).
- **What never goes:**
  - lab DB copies or dumps (they hold customer-like data and can be made again);
  - /app/memory/test_credentials.md;
  - any .env;
  - any secret value.
- **Secret scan first:** before every upload, scan the bundle's full history (all refs) for .env files and key-like values (SUPABASE_*, JWT_SECRET, ENCRYPTION_KEY, passwords). If anything is found, STOP and report. Do not upload and do not rewrite history.
- **Where:**
  - a separate private bucket (or a private prefix if a bucket cannot be made) named for dev backups, e.g. `kkt-dev-backup/`;
  - never inside the company-backup paths, never with public or signed links kept;
  - credentials from the preview (test) slot env only.
  - The website's Backups screens, lists, storage numbers and the nightly backup must show and do exactly what they did in Release 8.
- **Size:**
  - split files above SUPABASE_FILE_LIMIT_MB into numbered parts;
  - keep the last 3 uploads (prune only inside its own prefix);
  - check the free plan space (SUPABASE_PLAN_GB) first. If 3 copies would leave < 20 % free, keep 1 copy and report it.
- **Simplicity (AGENTS.md):** one small typed tool, `backend/tools/offbox_backup.py`, with `upload`, `list` and `restore-check`. Reuse the app's existing Supabase storage helper by import; do not change it. Retries only for network errors, with a clear exit code.
- **When:** run by hand after every tag (add it to the tag routine in FORK_GUIDE), first after phase-a2x. If Supabase is unreachable, the tag still stands, the failure is logged and retried at the next tag (diamond rule: never block a pocket on it).

## Functional requirements
- REQ-1354 [event] When a pocket is tagged, the backup tool shall upload the bundle, the forkpack, the handoff files and a manifest to the private dev-backup place in Supabase.
- REQ-1355 [unwanted] If the secret scan finds a secret or a .env file in what would be uploaded, then the tool shall stop with no upload.
- REQ-1356 [unwanted] If Supabase is unreachable, then the tool shall exit non-zero with "offbox: upload failed", and every local file stays unchanged.
- REQ-1357 [event] When `restore-check` runs, the tool shall download the newest upload into an empty folder, verify every sha256 and `git bundle verify`, and rebuild main and every tag with the same commit ids.
- REQ-1358 [always] The tool shall keep at most 3 uploads, deleting only inside its own prefix.
- REQ-1359 [always] The website's Backups screens, lists, storage numbers and nightly backup shall stay exactly as in Release 8.
- REQ-1360 [always] OB shall change no application file.

## Quality requirements
```
Q-310  Tag: OB.Recoverable
       Scale: refs (heads + tags) rebuilt from Supabase alone with the same commit id; sha256 mismatches
       Meter: restore-check into an empty /tmp folder (no access to /root/gr during the check), 2 runs
       Must: all refs / 0
       Plan: all refs / 0
Q-311  Tag: OB.NoExposure
       Scale: secret values or .env files in uploaded files; public or long-lived links created; objects outside the dev-backup prefix touched
       Meter: the pre-upload scan + a listing diff of the Supabase storage before/after + grep of the website backup API answers before/after
       Must: 0 / 0 / 0
       Plan: 0 / 0 / 0
```
