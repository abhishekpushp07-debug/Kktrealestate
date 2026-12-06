# Phase 3S: File & media storage — safe, measured, never full

Version: phase-3S (2026-11-21). Owner: "Add the File & media storage integration to my app." Finding: the app already uses Emergent's File & media storage (Emergent Object Store, Tigris-backed, via the universal key — KYC files, documents, photos, uploads, off-cluster backups). Platform facts (support): 5 GB per organisation, objects can't be deleted, no credits used, works in preview and production. Risk found: nightly off-cluster backup copies (~91 MB each on preview) and test-suite uploads (incl. 200 MB resumable tests) write to the same storage and can't be removed — the quota would fill and then KYC / document uploads would fail.

## Goal
File & media storage stays the one place for files, works the same in preview and production, and can never fill up by surprise: every byte written is counted, tests never write to it, backups are copied only when they matter, and the owner sees usage on System Health.

## Functional requirements
- REQ-464 [always] Every object written to storage shall be recorded in a storage ledger (path, bytes, purpose: kyc / document / photo / upload / generated / backup / test, uploaded by, created at, content hash).
- REQ-465 [always] System Health shall show "File storage used: X of 5 GB (Y %)" with a breakdown by purpose, amber at ≥ 70 %, red at ≥ 90 %.
- REQ-466 [unwanted] If usage reaches ≥ 95 %, then the system shall stop optional writes (off-cluster backups, re-generated documents) first and keep accepting KYC / document / photo uploads, with a red System Health line explaining why.
- REQ-467 [always] Tests and QA tools shall never write to the real storage: they use a local fake storage server; at most one tiny smoke check (≤ 1 KB) runs only when explicitly switched on.
- REQ-468 [always] Off-cluster backup copies shall follow a quota-aware policy: production weekly (and right after Start fresh), preview never by schedule (by hand only); skipped when the archive is identical to the last copy; System Health shows the last and next copy.
- REQ-469 [always] The same file uploaded again (same content hash) shall be stored once and linked again, not written twice.
- REQ-470 [always] Photos shall be resized on upload to at most 2,560 px on the long side and stored as compressed JPEG / WebP (original kept only when it is already smaller); PDFs and other documents are stored as uploaded.
- REQ-471 [always] Usage shall be estimated from the ledger plus a one-time scan of what the app wrote before this phase (records + logs), and the report shall state how much the past test runs and backups used.

## Quality requirements
```
Q-73  Tag: Ops.StorageQuota
      Scale: bytes written to real storage by one full test-suite run (both modes)
      Meter: storage ledger + fake-server counters
      Must: ≤ 1 KB
      Plan: 0
Q-74  Tag: Ops.StorageVisible
      Scale: objects written by the app that are missing from the storage ledger
      Meter: compare ledger to every write path (code scan + test)
      Must: 0
      Plan: 0
```

## Non-goals
Moving existing files · deleting objects (not possible) · another storage provider · changing who may see which files.
