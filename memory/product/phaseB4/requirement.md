# Phase B4: Auto backup to Supabase, always, verified, visible

Version: phase-b4 (built on phase-b3)

## Goal
Every night a complete, verified copy of all records lands in Supabase. It is kept for 30 days and shown on System Health. If anything ever happens to the main database or the Emergent store, there is a proven offsite copy and a written restore guide. This pocket comes before any multi-company migration, so a safe copy exists first.

Overview: F-97. The current backup is Phase 3V, REQ-735…741.

## Owner words (2026-11-30 night)
"Make auto backup option connected to supabase. If problem make it tomorrow."

## Facts found in the code (2026-11-30)
- `services/backup_py.py` makes one gzip BSON stream with a SHA-256 manifest and per-collection counts.
  - Primary copy: Emergent object storage `kkt-erp/backups/{env}/{date}/`.
  - Secondary copy: Supabase `kkt-docs` at `{env}/_backups/{date}/`. It is made only when Supabase routing is on, and is **skipped** above 80 % of the plan or above the per-file limit.
  - The backup runs once per IST night under the leader lease, with 3 retries, and keeps 30 days.
  - "Download backup now" exists. System Health reads `last_backup`.
- Supabase URL and key are set in both slots, and production uses its own live project.
- The live audit collection alone is over 500 MB, so a single-file Supabase copy is likely being skipped on production today. This is the gap.

## Functional requirements
- REQ-973 [always] Every nightly backup shall also be stored in the private Supabase backup location of its own environment (preview → preview project, production → live project), never in the other.
- REQ-974 [always] The Supabase copy shall be split into numbered parts of at most 45 MB each (or the configured file limit, if smaller), plus a manifest listing each part's size and SHA-256 and the whole stream's SHA-256.
- REQ-975 [event] When the Supabase copy finishes, the system shall read every part back and check each part's SHA-256, the whole stream's SHA-256 and the per-collection counts against the database.
- REQ-976 [event] When the check passes, System Health shall show "Supabase copy: <IST date time> · <size> · <N> parts · verified ✓" next to the existing backup line.
- REQ-977 [unwanted] If the Supabase copy fails or does not verify, then System Health shall show "Supabase copy failed — <reason>" in red, the system shall retry within the hour (up to 3 times), and the Emergent copy shall still count as that night's backup.
- REQ-978 [unwanted] If Supabase storage use is above 75 % of the plan, then System Health shall show "Supabase storage <x>% full" in amber, and the copy shall still run (interpreted).
- REQ-979 [unwanted] If the new copy would take Supabase storage above 90 % of the plan, then the copy shall be skipped with "Supabase copy skipped — storage <x>% full", so customer file uploads always keep room (interpreted).
- REQ-980a [always] (orchestrator decision 2026-11-30, supersedes the retention part of REQ-979/980) Retention shall be adaptive. Before a new copy, if it would push Supabase use above 75 %, the oldest Supabase backups shall be deleted first. Only backups older than the newest verified copy may be deleted, and at least 2 verified copies shall always be kept. A night shall never be skipped for retention reasons; the 90 % skip applies only when customer files themselves fill the plan. System Health shall show "Supabase keeps N days", in amber if N < 7.
- REQ-980b [always] The plan size shall come from SUPABASE_PLAN_GB when set. Otherwise it shall be 100 GB on production (the owner confirmed Mumbai Pro on 2026-11-22) and 1 GB on preview. System Health shall show the value in use and where it came from.
- REQ-980 [always] Supabase backups shall be kept for 30 days. An older backup's parts shall be deleted only after a newer backup is verified, so there is never zero verified copies.
- REQ-981 [event] When the Owner presses "Back up to Supabase now" in System Health, the system shall run one verified backup to both stores with a progress bar and write a history row. (Permission `admin.data.backup`, unchanged.)
- REQ-982 [unwanted] If a backup is already running, then "Back up to Supabase now" shall show "A backup is already running" and not start a second one.
- REQ-983 [always] On the preview, a restore drill shall download the latest Supabase parts, reassemble them, verify every SHA-256, load them into a scratch DB, prove that the counts and the Q-96 checksum equal the source, and then drop the scratch DB.
- REQ-984 [always] The restore guide shall explain, step by step, how to restore from the Supabase copy when the Emergent store is unavailable.
- REQ-985 [always] The backup shall stream with bounded memory and shall run at night, so requests during a backup stay within Q-185.
- REQ-986 [always] Backup parts shall stay private, and a download link shall be signed, short-lived and given only to permitted users.
- REQ-987 [always] "Download backup now", the nightly schedule, the leader lease and the existing Emergent copy shall behave exactly as today.

## Quality requirements
```
Q-183  Tag: Records.OffsiteFresh
       Scale: hours since the last verified Supabase copy, on System Health
       Meter: System Health + automated test with a skipped/failed night
       Must: ≤ 26
       Plan: ≤ 25
Q-184  Tag: Records.RestoreTruth
       Scale: collections whose count or checksum differ after restoring from Supabase parts into a scratch DB
       Meter: restore drill on preview data and on the 1,500-booking volume copy
       Must: 0
       Plan: 0
Q-185  Tag: Speed.DuringBackup
       Scale: % increase in hot-read p95 (Home bundle, booking detail, one Powerful report) while a backup runs, 30 trials
       Meter: lab run on the volume copy
       Must: ≤ 30
       Plan: ≤ 10
Q-186  Tag: Records.Memory
       Scale: peak extra MB of the backend worker during a backup of the volume copy
       Meter: lab measurement
       Must: ≤ 400
       Plan: ≤ 200
Q-187  Tag: Safety.CrossEnv
       Scale: backup parts written to the other environment's Supabase project or folder
       Meter: automated guard test
       Must: 0
       Plan: 0
```
