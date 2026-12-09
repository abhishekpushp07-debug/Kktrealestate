# OB: off-box code backup to Supabase, report

Branch `ob` from phase-release-8, tag **phase-ob → 4fa7d31** (first tagged on cabd1b9; re-tagged after the post-tag upload's scan caught the tool's own fake JWT fixture, see below), not merged (main frozen). The diff vs phase-release-8 is 2 files: `backend/tools/offbox_backup.py` and `backend/tests/test_offbox_backup.py`. 0 application files changed. The app's Supabase helper (`supa.py`) is reused by import only; the app's host-proof code is unchanged.

| Check | Result |
|---|---|
| Secret scan, full bundle history (every blob incl. gzip, every path ever committed, live values of every *KEY/SECRET/TOKEN/PASSWORD env var) | no .env, no test_credentials.md, no live secret value. **Known finding (root-accepted):** `backend/e1_tests/tscheck_mc2_company.json` and `tscheck_mc4_company.tok` (commit cd3112c) each hold one expired 15-min HS256 preview access token. `_mc2.py`/`_mc4.py` read these files, so they stay; they are listed in every manifest as `known_findings`. History is not rewritten. |
| Preview-only guard | before any Supabase call: the ref in SUPABASE_URL must equal SUPABASE_PREVIEW_PROJECT_REF (compared in memory, never printed), else exit "offbox: not the preview project"; env folder must be `preview`; MONGO_URL forced to a dead port (the tool has no DB). Then an in-process host mark (the app's proof needs a DB write). Tested. |
| Sends | kkt_branches.bundle, memory/forkpack/*, /root/HANDOFF_*.md, /root/*/steps.md, plus manifest.json (sha256, parts, bundle heads). Never .env*, test_credentials.md, archives/bson/dumps, lab paths (tested). |
| Where | new private bucket `kkt-devbackup` (public=false, 50 MB/file, octet-stream only), `preview/devbackup/<stamp>/`. Files are split by SUPABASE_FILE_LIMIT_MB. The tool never signs a link. |
| Keep | 4 uploads (60 files, 173.5 MB each) → 3 stamps kept (`uploads.log`). The 20 %-free rule is measured against the dev-backup size only: the tool cannot list prod/ (the app's own_folder rule), so the website's other usage is not counted. |
| JRN-796 before/after (`before.json`, `after.json`) | kkt-docs/kkt-kyc/kkt-media preview listings are identical (names, sizes, eTags). /api/admin/backups and ops.backup/storage are identical except local-disk free/used (A2X logs running) and the offsite `age_h` clock. The nightly last_backup is unchanged. |
| restore-check (Supabase only → empty /tmp) | 3 runs (2 + 1 on the tagged tip cabd1b9): 60/60 sha256 OK, 61/61 refs same commit ids, rc=0. |
| Tests on cabd1b9 and 4fa7d31 | `tests/test_offbox_backup.py` 6 passed; ruff check + format clean. |
| Post-tag scan | the first post-tag upload STOPPED (correctly): `tests/test_offbox_backup.py` at 80f0a9c…cabd1b9 had a JWT-shaped literal, a fake unsigned fixture ({"sub":"xxxxxxx"}, signature 'signaturesignature'). 4fa7d31 builds it at runtime and lists the old path as known. History is not rewritten. |

FORK_GUIDE tag routine: after every tag, `offbox_backup upload` then `restore-check`. If Supabase is down, log it and retry at the next tag; never block the tag (docs 99e0aa3).
