# Phase 3V: Storage proof (files and saved records)

Version: phase-3v

## Goal
Every file the company uploads, and every record it saves, is provably stored, private, recoverable and in the right place. This applies on billpe.com as well as the preview. The owner can see it with one look and prove it with one click.

## Owner words
- 2026-11-25: "Please take care that storage pipeline works perfectly." This covers both File storage and Saved records.
- He approved the plan: "every upload tested end to end …", "a one-click Test storage button in System Health …", and "Daily backup of your data: a private, automatic copy of all your records every night, kept for 30 days, plus a Download backup now button".
- Golden rule: "do not break what you have already built … small pockets".

## Facts from the code read (explore, 2026-11-25)
- **Files:** Supabase buckets `kkt-media`, `kkt-docs` and `kkt-kyc`, all private, under the folders `{preview|prod}/{company}/…`.
  - The Emergent object store is the default store, plus `STAY` paths for generated PDFs and backups.
  - Several guards exist: `dormant`, `host_ok`, `own_folder` and `KKT_STORAGE_GUARD`.
  - Uploads write the file first and then the DB row.
- **Gaps found:**
  1. There is no write/read round-trip check; System Health only pings.
  2. `GET /files/{id}/url` and `GET /files/{id}` check only the company, not entity or project access (non-KYC).
  3. `own_folder` is one-way: a prod process is not blocked from `preview/`.
  4. In the documents flow, an upload whose DB insert fails leaves an unreferenced object.
  5. There is no scan for files without a pointer.
  6. HEIC is accepted but gets no viewable variant.
  7. Size/type messages are inconsistent.
  8. The nightly mongodump goes to a local `BACKUP_DIR` (container disk, ephemeral) only when `BACKUP_ENABLED=1`. The offsite copy is weekly. mongodump may not exist in the production image.
  9. Nothing shows "last backup" or offers "Download backup now" in System Health.

## Functional requirements

### 3V-1 Files: proof and hardening
- REQ-722 [event] When the Owner or a Super Admin presses "Test storage" in System Health, the system shall run a round-trip on each bucket and show the result per bucket. The round-trip is:
  1. write a small probe file under `{env}/_healthcheck/`;
  2. read it back;
  3. compare its SHA-256;
  4. make a signed link;
  5. delete it.
  The result reads, for example, "Storage OK · folder prod · kkt-media ✓ kkt-docs ✓ kkt-kyc ✓ · 240 ms".
- REQ-723 [unwanted] If any step fails, then the result shall name the bucket and the step in plain words (e.g. "kkt-kyc: could not read back — storage may be down"). No probe file shall be left behind.
- REQ-724 [always] System Health shall show the live storage facts: provider, folder (preview or prod), connected status, used and limit per bucket, and the last integrity check.
- REQ-725 [always] A file link (`/files/{id}/url`, `/files/{id}`, download) shall be given only to a user who may view the record the file belongs to (project, customer, booking or company), with the same rule as that record's screen. KYC keeps its stricter reveal rule.
- REQ-726 [unwanted] If a user without access to the parent record asks for a file, then the system shall answer "You don't have access to this file" and write nothing.
- REQ-727 [always] A production process shall never write, read, sign or delete under `preview/`. A preview process shall never do so under `prod/`.
- REQ-728 [unwanted] If saving the record fails after the file was stored, then the system shall delete that stored file. This applies to every upload path, including Documents.
- REQ-729 [event] When the nightly integrity job runs, the system shall also list stored files that have no record (files without a pointer) in a read-only report. It shall delete nothing automatically.
- REQ-730 [event] When an HEIC photo is uploaded, the system shall keep the original and make a JPEG display version, so that it opens on every device.
- REQ-731 [unwanted] If a file is too big or of a type that isn't allowed, then the upload shall stop before sending. It shows one plain message per surface, e.g. "This file is 22 MB. The limit here is 15 MB." or "Only PDF, JPG, PNG or WEBP can be added here." The existing limits are unchanged.
- REQ-732 [unwanted] If the connection drops or storage is slow during an upload, then the system shall retry and show "Uploading… retrying". After the retries are used up it shows "Upload failed — nothing was saved. Try again." No half record is ever left.
- REQ-733 [always] Every upload surface shall pass the same end-to-end proof:
  - upload, see it, open or download it, replace it, remove it;
  - a wrong type or oversize file is refused;
  - another company's or another project's user is refused.
  The surfaces are: project photos and cover, documents panel (customer, booking, flat), KYC slots, agreement and registration files, construction photos, company logo, service-request attachments (staff and portal) and CMS media.
- REQ-734 [always] A customer on the portal shall see and download only the documents shared with their own bookings.

### 3V-2 Saved records: nightly backup you can see
- REQ-735 [always] Every night, the leader process shall make one backup of all business records. The backup uses Python, so it needs no mongodump binary. It is compressed, carries a SHA-256 manifest and per-collection counts, and is stored off the server in private object storage under `backups/`. It is kept for 30 days.
- REQ-736 [event] When a backup finishes, the system shall read it back, check its SHA-256 and compare its per-collection counts with the database. System Health then shows "Last backup: <date time> · <size> · verified ✓".
- REQ-737 [unwanted] If a nightly backup fails or cannot be verified, then System Health shall show "Backup failed — <reason>" in red, and the system shall retry within the hour.
- REQ-738 [event] When the Owner presses "Download backup now", the system shall make a fresh verified backup, give the Owner a download link that expires, and write an audit entry. (Permission: `admin.data.backup`.)
- REQ-739 [always] On the preview, a restore drill shall load the latest backup into a scratch DB, prove that its counts and its Q-96 checksum equal the source, and then drop the scratch DB. The drill is documented as a step-by-step restore guide.
- REQ-740 [always] Two or more production copies shall never run the nightly backup twice for the same night. The existing leader lease is used.
- REQ-741 [always] Backups shall never be written into the app folder or the database itself.

### Safety (golden rule)
- REQ-742 [always] No existing file, record, figure or screen shall change, apart from the access refusals in REQ-725 for users who should not see a file. Proof: harness 0 differences, tie-out 0, oldmodel 8/8, Q-96 identical, both suite modes with 0 new failures, CI build clean, and the deployment check passing.
- REQ-743 [always] Every legitimate viewer who opens a file today shall still be able to open it after REQ-725. A test opens every file kind as each role that has view permission on its parent.

## Quality requirements
```
Q-121  Tag: Storage.RoundTrip
       Scale: % of "Test storage" runs that pass on a healthy store (30 runs)
       Meter: automated runs against fake_supabase in tests + 3 real runs on the preview
       Must: 100
       Plan: 100
Q-122  Tag: Storage.NoOrphans
       Scale: stored objects left with no record after 20 forced failures (DB insert failing after upload) across all upload paths
       Meter: test with fault injection
       Must: 0
       Plan: 0
Q-123  Tag: Storage.Privacy
       Scale: file links returned to a user without view access to the parent record, over every file kind × role pair
       Meter: test matrix
       Must: 0
       Plan: 0
Q-124  Tag: Records.BackupFresh
       Scale: hours since the last verified backup, as shown in System Health
       Meter: System Health
       Must: ≤ 26
       Plan: ≤ 24
Q-125  Tag: Records.Restorable
       Scale: count/checksum differences between source and restored scratch DB
       Meter: restore drill (preview)
       Must: 0
       Plan: 0
Q-126  Tag: Speed.TestStorage
       Scale: seconds for "Test storage" to show the result
       Meter: browser
       Must: ≤ 5
       Plan: ≤ 2
```
