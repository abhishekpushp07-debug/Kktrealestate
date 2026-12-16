# Phase OB journeys

- id: JRN-793
  steps: after the phase-a2x tag, run the secret scan, then `offbox_backup upload`
  expected: the scan reports 0 findings; the upload lists every file with its size and sha256, split into parts where above the file limit; the manifest holds every head and tag of the bundle; exit 0

- id: JRN-794
  steps: run `offbox_backup restore-check` into an empty /tmp folder, without reading /root/gr
  expected: every sha256 matches; `git bundle verify` OK; a clone has main, every branch and every tag with the same commit ids as /app and the local bundle; 2 runs, both pass

- id: JRN-795
  steps: put a fake key-like line into a scratch copy and run the scan on it; separately, block the network to Supabase and run upload
  expected: the scan stops with the finding and no upload happens; the blocked upload exits non-zero with "offbox: upload failed" and no local file changes

- id: JRN-796
  steps: list Supabase storage and call the website's Backups APIs before and after 4 uploads
  expected: only objects under the dev-backup prefix are new; at most 3 uploads are kept; nothing else was added, changed or deleted; the Backups screens/APIs show exactly the same lists and numbers; no public or long-lived link exists

- id: JRN-797
  steps: git diff --stat phase-release-8..phase-ob; full suites sa + rs; static
  expected: only backend/tools/offbox_backup.py, its test and memory/ paths changed; 0 failures; tag phase-ob; FORK_GUIDE's tag routine says "after every tag: offbox_backup upload"
