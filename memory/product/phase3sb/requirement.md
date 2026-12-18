# Phase 3SB: Supabase media pipeline — every picture and PDF in Supabase Storage

Version: phase-3SB (2026-11-22). Owner: "Build the proper, most perfect, most elegant, and, most importantly, highly fast and most efficient Supabase so that, from here on, all the project pictures and PDFs are saved in Supabase … The textual memory will be saved in Emergent server and Emergent storage, and the pictures and PDFs will be saved in Supabase storage." R1 is paused at a checkpoint until this phase is done. Builds on 3S (storage ledger, real-storage guard, dedupe, photo resize) and R0 (Elite documents generated on demand). Locked rules unchanged; additive; never billpe.com.

## Decisions (orchestrator, under the owner's authority)
- **Split:** all records and text stay in MongoDB (Emergent). Every uploaded **picture** (project / site / flat photos, logo, handover photos, KYC images) and every uploaded **PDF / document** (KYC PDFs, agreements, sanction letters, registered copies, any attachment) goes to **Supabase Storage**. Database backups are text data → stay with Emergent (owner's split), on the 3S weekly policy.
- **Generated PDFs** (invoices, receipts, letters, report books) stay generated on demand (same bytes every time) and are not stored — that is faster and never fills storage.
- **Buckets (private):** `kkt-media` (pictures), `kkt-docs` (PDFs and other documents), `kkt-kyc` (KYC — strictest access). Paths: `{env}/{company}/{kind}/{yyyy}/{mm}/{sha256}.{ext}` — `env` = preview / prod so one Supabase project can serve both safely; content-hash names make every upload idempotent and deduplicated.
- **Speed:** the browser uploads **directly to Supabase** with a short-lived signed upload URL issued by our server after the permission check (no double hop through our server); files > 6 MB use Supabase resumable (TUS) uploads with progress; our server then confirms the upload (size, type, magic bytes from the first bytes), records it, and makes picture variants (thumbnail 320 px + display 1,600 px WebP) once. Lists show thumbnails; full size only on open. Downloads use short-lived signed URLs (10 min; KYC 60 s), cached until just before they expire.
- **Security:** the Supabase **service-role key lives only on the backend** (never in the browser). Buckets are private; every view goes through our permission check; KYC views are logged.
- **Reliability:** retries with backoff inside the request time; uploads never confirmed are cleaned after 24 h; nightly integrity check (every file record has its object and variants); Supabase down → clear "Storage unavailable — try again" (no silent fallback writes).
- **Existing files:** copied once from Emergent storage to Supabase with checksum verification and switched over; reads fall back to the Emergent copy until each file is verified; nothing is lost; Emergent copies stay (they can't be deleted).
- **Tests** use a local fake Supabase server; the 3S real-storage guard extends to Supabase (0 real writes from tests).

## Functional requirements
- REQ-516 [always] A storage-provider layer shall route by kind: pictures → Supabase `kkt-media`, documents / PDFs → `kkt-docs`, KYC → `kkt-kyc`, database backups → Emergent; every write recorded in the 3S ledger with provider, bucket, path, bytes, hash.
- REQ-517 [event] When a user uploads, the server checks permission and issues a signed upload URL (resumable for > 6 MB); the browser uploads straight to Supabase with a progress bar; the server confirms (size, type, magic bytes) and records the file; an unconfirmed or wrong-type upload is rejected and removed.
- REQ-518 [always] Pictures get a 320 px thumbnail and a 1,600 px display copy (WebP) made once at upload; lists use thumbnails; the original is kept.
- REQ-519 [always] Files open through short-lived signed URLs after the permission check (10 min; KYC 60 s, every KYC view logged); signed URLs are cached until shortly before expiry.
- REQ-520 [always] The same content uploaded again is stored once (content-hash path) and linked again.
- REQ-521 [always] File size limits per bucket follow the Supabase plan (free plan 50 MB per file; Pro higher) and are shown in the upload control; the 3S photo resize stays.
- REQ-522 [always] A one-time migration copies every existing picture and document from Emergent storage to Supabase with checksum verification, switches each record when verified, and reports counts and bytes; until verified, reads fall back to the Emergent copy.
- REQ-523 [always] System Health shows "Supabase storage: connected · X GB used of plan · last integrity check" with breakdown by bucket and kind, amber at 70 %, red at 90 % of the plan; the nightly check lists missing objects / variants.
- REQ-524 [unwanted] If Supabase is unreachable, uploads and opens show "Storage unavailable — try again" within the request time; nothing is written elsewhere silently.
- REQ-525 [always] Uploads never confirmed are deleted after 24 h; files that belong to records are never deleted (history kept forever).

## Quality requirements
```
Q-84  Tag: Media.Speed
      Scale: p95 ms — issue signed upload URL; confirm upload; issue signed view URL (server time); list of 50 thumbnails first paint
      Meter: perf tool on preview
      Must: ≤ 150 / ≤ 400 / ≤ 100 / ≤ 1,000
      Plan: ≤ 80 / ≤ 250 / ≤ 50 / ≤ 600
Q-85  Tag: Media.Integrity
      Scale: file records without a verified object (or variants) after migration and after the nightly check
      Meter: integrity check + migration report
      Must: 0
      Plan: 0
Q-86  Tag: Media.Security
      Scale: ways to read a private object without our permission check (public bucket, long-lived URL, key in browser bundle)
      Meter: bundle scan for the service key, bucket policy check, URL expiry test
      Must: 0
      Plan: 0
Q-87  Tag: Data.NoChange
      Scale: differences in any figure / report / screen after 3SB
      Meter: equivalence preview / medium / volume
      Must: 0
      Plan: 0
```

## Non-goals
Moving database records or backups to Supabase · Supabase Auth / database · Supabase image transformations (plan-dependent; we make our own variants) · deleting Emergent copies.
