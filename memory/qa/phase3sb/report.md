# Phase 3SB — Supabase media pipeline · QA report

**Status: built and gated against the local fake Supabase. Real-project smoke NOT run: the owner has not provided
`SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` yet.** While the keys are absent, the feature stays dormant: every upload
uses Emergent storage exactly as before, and System Health shows "Supabase storage: not connected — add keys to switch on · Media folder: preview".

## What was built
| Area | Where |
|---|---|
| Provider layer: pooled HTTP/2 keep-alive httpx clients (async and sync), timeouts sized to the payload, 3 tries with backoff. Failure → 503 `STORAGE_UNAVAILABLE` "Storage unavailable — try again", never written anywhere else | `backend/supa.py` |
| Routing by kind: pictures → `kkt-media`, PDFs/documents → `kkt-docs`, KYC → `kkt-kyc`. Backups, generated copies (exports/brochures/docs), upload parts and Emergent-original thumbs stay on Emergent | `storage.provider_for`, `supa.bucket_for` |
| Path `{media folder}/{company}/{kind}/{yyyy}/{mm}/{sha256}.{ext}`. Media folder comes from `ERP_PUBLIC_URL` (host with preview.emergentagent.com or localhost → preview, otherwise prod). MEDIA_ENV is never read. Logged at start-up and shown on System Health | `supa.env_name` |
| Ledger: every Supabase write records provider, bucket, path, bytes, sha256, real flag and company. Emergent quota maths excludes Supabase rows | `supa.ledger`, `storage.usage_bytes`, `ops.file_storage_status` |
| Direct browser upload: sign (permission + type + plan size check; same content for the company → linked again) → signed PUT, or TUS > 6 MB (tus-js-client, resumable, progress) → confirm (HEAD + first 4 KB in parallel, magic-byte check; wrong/short → rejected and removed). Background work: full sha256 read-back, the 2,560 px fit, 320 px thumb + 1,600 px display WebP (KYC variants stay in kkt-kyc). The server upload path is kept as fallback and for server-made files | `routers/media.py`, `services/media.py`, `components/common/ResumableUpload.jsx` |
| Signed view links: 10 min (KYC 60 s, each issue audited `kyc.file_reveal`). Lists pre-sign a whole page with one batch call per bucket; the view-link cache lives until shortly before expiry. In-process cache (Redis is off in this deployment) | `supa.sign_view / prewarm`, `files.list_files`, `/api/media/v/{id}/{name}` |
| Switch-on at start-up when both keys exist: create/verify the 3 private buckets (limits + MIME lists) → only then route new uploads → start/resume the one-time migration in the background. Also available as `POST /api/media/switch-on` | `media.switch_on`, `server._supabase_buckets` |
| Migration: files, documents, cms_media, construction_photos, project photos/covers, any `attachments[]`. Copy → sha256 read-back → switch the record (old key kept as `legacy_storage_key`). Idempotent (content-hash path, upsert) and resumable; report in settings `media_migration` and on System Health | `media.migrate` |
| Nightly (leader loop): 24 h orphan clean-up + integrity check (every Supabase object and variant present) → System Health "last integrity check" | `media.nightly_loop` |
| System Health line: connected · GB used of plan (`SUPABASE_PLAN_GB`, default 1) · amber 70 % / red 90 % · per bucket/kind · media folder · migration progress | `components/common/SupabaseStorage.jsx` |
| Fake Supabase covering REST, signed upload/view, batch sign, TUS, bucket limits, injectable delay (`POST /delay?ms=`) | `backend/tools/fake_supabase.py` |

## Gates (run_3sb.sh → gates.log)
| Gate | Result |
|---|---|
| Affected files, standalone (18 files) | **104 passed** |
| Affected files, replica set (KKT_TXN_STRICT) | **104 passed** |
| Full standalone suite | 1101 passed, 13 skipped, 6 failed (18m17s). 5 were fixed and the 8 affected files re-run green (50 passed): the public signed-variant route added to 2 allow-lists, 2 R1 business-day slips, 1 R1 checkbox guard exception, and my own migration-test record that lacked block_id. **1 remains, pre-existing data: `test_story_sequences_have_no_gaps_inside_one_rebuild` — preview `payments KKT/2627` has gaps 51367, 51369, 51370**, created 22 Nov 05:11 UTC by an R0-tester-seed-style run (customer.create / project_loan / payment.post burst from 127.0.0.1) before 3SB started. Not caused by 3SB; data left untouched for root's decision |
| Real File & media storage writes / real Supabase writes during the suite | **0 / 0** (guard + session check) |
| Tieout (preview) | **0 failed** (524 PASS lines) |
| Equivalence, pre-3SB `ecac28c` vs tree (preview / medium / volume) | see `equivalence.log` |
| Bundle rebuild / served check | build exit 0 · served `main.353e28e6.js` = build |
| Q-86 bundle scan | `SUPABASE_SERVICE_ROLE_KEY`, `service_role`, the fake key and `KKT_SUPABASE_KEY` absent from 241 bundle files; no `REACT_APP_SUPABASE*`. Real key value not scannable (not set) |

## Q-84 media speed (fake Supabase; `q84.json`)
| p95 | same region (0 ms) | cross-region (250 ms injected per server ⇄ Supabase call) | target (cross) |
|---|---|---|---|
| sign | 49 ms | 300 ms | ≤ 150 (≤ 400) |
| confirm | 57 ms | 309 ms | ≤ 400 (≤ 700) |
| view-link issue | 4 ms | 4 ms | ≤ 100 |
| list of 50 thumbnails, first paint | 445 ms | 430 ms | ≤ 1000 |

Each step costs one round trip: sign = 1 call, confirm = HEAD and range read in parallel, lists = 1 batch sign per bucket. Variants and the checksum run in the background.

## Q-85 migration
On the fake: a copied Emergent construction photo is verified by sha256 and switched (`legacy_storage_key` kept). The integrity check then finds nothing missing for it, and a second run is idempotent. **On the real project: not run (no keys).** It starts on its own at switch-on; progress and "missing" show on System Health and at `GET /api/media/migrate`.

## Security (Q-86)
- Buckets are private (verified at switch-on; any public bucket blocks routing). The fake has no public path for private buckets.
- Browsers only get short-lived signed upload/view URLs. The service key lives only in the backend env.
- KYC links last 60 s and every issue is audited. A KYC view without `sales.kyc.reveal` returns 403.
- Expired links fail (test).

## Open
- Real-project smoke (one tiny upload + view + clean-up, `KKT_SUPABASE_SMOKE=1` allows a single ≤ 1 KB write under the guard): **NOT RUN — keys not provided.**
- Preview receipt-number gaps above: a numbering concern for root (allocation before a failed post?), outside 3SB.

## Receipt-number gap: root cause and fix (22 Nov 2026)
**Root cause:** `POST /api/payments` took the internal receipt number (`counters` `$inc`) before the cap checks
(`_check_cap`, `_reserve_split`, `reserve_cap`) and before the insert. When a post was refused after that point
(HTTP 409 from the cap guard), the number was used up but no payment row existed, so the series had a hole.
Preview runs standalone (no replica set, no `KKT_TXN_STRICT`).

- **Preview gaps:** 51367, 51369 and 51370 = request ids 734fcd8f9c5b418c, de0692db9bfc4dc7 and 85df28460dfb455b. All three are 409 posts from `tools/r0_tester_seed.py` at 05:11:47 UTC on 22 Nov.
- **Earlier refusals were not affected:** validation refusals such as P5_NOT_FOR_ACCOUNT and SHARE_MISMATCH (422) happen before numbering, so they never burned numbers.
- **Tax-invoice / P5-receipt series (`doc_numbers`):** allocated only after the payment row exists (`max+1` with a unique index), so they cannot be burned. The series audit shows no breaks on preview (17 numbers), and medium/volume have none issued.
- **Other entry points:** none take a receipt number. The portal does not post payments, there is no bulk/import path, and a retry with the same idempotency key returns the prior payment.

**Fix (`services/receipt_series.py`):** the payment insert itself takes the number, after every check, as one write.
- **Uniqueness:** enforced by a unique index on (company, FY series, seq) plus the existing unique `receipt_number` index.
- **Races:** a concurrent winner of the same number makes the post retry with the next one.
- **Counter:** `counters` is now only the never-reset high-water mark, moved forward with `$max` after the insert commits, so reseeds still carry on.
- **Failures:** a refusal, a busy lock or a write exception leaves no number used (cap compensation unchanged).

**Tests:** `tests/test_receipt_gapfree.py` covers the cap refusal (BUCKET_EXCEEDS_AGREED), P5_NOT_FOR_ACCOUNT / SHARE_MISMATCH, a busy booking lock (BOOKING_BUSY), an exception mid-write (a Mongo validator rejects the insert; the cap is released), and 20 concurrent posts over 2 servers with refusals mixed in (unique and contiguous). Each test also checks the doc-series audit. Results:
- Standalone: 12 passed (with test_phaseR0, including the 20-concurrent receipts test).
- Replica set: the first run found one more hole. It came from a test, not the app: `test_phase_k_p0::test_pending_cheque_headroom_warning` deleted the payments it had posted. It now bounces them instead. Replica-set re-run: see `final3.log`.

**Skipped-numbers register:** `number_skips` (audited `numbering.skip_registered`) holds the 3 preview numbers with series, FY, seq, reason, source call and timestamp, written by `tools/register_skips.py`. The gap check (`tools/story_logic_check.gaps`) accepts only registered skips, so any other gap still fails.
- **Medium** (`kkt_medium`, scratch copy) has 2 unregistered gaps: receipt 2526/29264 and 2627/50370. They were not registered and their source is unknown (older drills on that copy).
- **Tax-invoice / P5 numbers:** none affected anywhere.

**Equivalence medium:** `outstanding-v2 group_by=customer` differs only in the order of tied rows and in the "unit" label. Per customer, both old and new code pick "the first booking" without a stable order. The 442 rows, ignoring the label, and all totals are identical. This existed before 3SB and is still open (proposal: sort bookings by booking number before choosing the label).

**Supabase plan size:** set `SUPABASE_PLAN_GB` (for example 100 for Pro) in backend env/secrets with no code change; it is read on every status call. The amber 70 % and red 90 % bands are percentages of that value.

## Final gates after the numbering fix (final3.log)
- **Full standalone suite:** 1113 passed, 11 skipped, 1 failed (17m46s). The failure, `test_phase_p::test_demand_register_grouping_ties_out_to_ledger_udhar`, is a test bug: its If-None-Match request left out `per_group=500`, so once the suite had added demand rows the default page differed and returned 200. Fixed in the test; the file re-ran green. Real writes during the suite: 0 to Emergent File storage, 0 to Supabase.
- **Replica-set affected files (11 files, KKT_TXN_STRICT):** 78 passed, including the gap-free tests.
- **Tieout:** 0 failed.
- **Equivalence:** preview 0 differences, volume 0 differences. Medium differs only in tie order and the "unit" label (above).
