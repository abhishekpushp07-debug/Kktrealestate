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
