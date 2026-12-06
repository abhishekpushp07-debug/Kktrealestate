# Phase 3SB — live Supabase (22 Nov 2026)

Project `rkipwgdbrcttfvdwsdtw` (shared by preview and live; folder split by ERP_PUBLIC_URL). Key never printed.

## Order of events
- 10:06:47 keys saved; 10:07:44 SUPABASE_PLAN_GB re-saved = 100 (the earlier 8 was never used for anything: plan size only colours the System Health line, nothing blocks on it).
- The backend loaded the keys; start-up switch-on was **held by the new smoke gate** (`waiting for the real smoke`), so no buckets, routing or migration before (a)–(c).
- 10:09:50 real smoke passed (`tools/supa_real_smoke.py`, result in `settings.supabase_smoke`).
- **Then the migration started by itself**: my edit to `supa.py` (a fix found by the smoke) hot-reloaded the backend, and start-up switch-on saw the passed smoke and ran (d). All of (a)–(c) had passed first, but I did not start (d) deliberately.

## (a) Real smoke (≤ 1 KB)
| Step | Result |
|---|---|
| upload 68 B PNG → `preview/_smoke/…` | ok, 597 ms |
| signed view | 200, same bytes |
| signed link, 2 s TTL, read after 5 s | refused (400) |
| public URL / anonymous read | refused (400 / 400) |
| delete, then HEAD | gone |

## (b) Region and latency
- The project's region is not exposed by the Storage API or response headers (`sb-project-ref`, `sb-gateway-mode: direct`; `cf-ray …-ORD` is the Cloudflare edge nearest our server, not the project). Owner to confirm in Dashboard → Settings → General.
- Server → Supabase: cold TLS 816–890 ms; pooled HTTP/2 median **285 ms** (267–289 warm), consistent with a Mumbai project seen from this server (planned ~250 ms).
- Measured live: photo signed link 300 ms first, **3 ms cached**; confirm of an 88 KB photo 2.2 s (HEAD + first bytes + hash on ~285 ms round trips).

## (c) Buckets
`kkt-media` private, 50 MB · `kkt-docs` private, 50 MB · `kkt-kyc` private, 10 MB.

## (d) Migration (finished 10:13:52)
53 records copied, **53 verified by sha256**, 0 missing sources, 0 failed, 10.6 MB. 27 distinct objects (same pictures were stored once, by content hash). Integrity check: 61 checked, 0 missing.
Emergent originals kept: all 50 construction photos keep `legacy_storage_key`, still readable, byte-identical to the Supabase copy.
Census (list API): `kkt-media/preview` 27 objects 11.08 MB · `prod/` 0 in every bucket.

## Real-project bugs found and fixed (the fake now mirrors each)
1. A missing object answers 400/422 (`NoSuchKey`; HEAD has no body), not 404 → `head()` raised. Fixed in `_missing()`.
2. Signed TUS uploads must go to `/upload/resumable/sign` (the plain endpoint wants a JWT: "Invalid Compact JWS"). The browser's 7.4 MB upload failed until fixed.
3. Signing a missing object is refused (the fake used to sign anything).
4. The usage ledger added a row per put, so re-puts of a content-hash path were counted again (73 rows / 20.9 MB vs 27 real objects / 11.08 MB). Now one row per object; preview duplicates collapsed.
5. The staff photo link proxied the bytes through our server (~1.6 s each from Supabase). It now redirects (307) to a cached signed URL.

## Browser upload (Construction → SGH Tower A → milestone 1 → Stage photos & documents)
- `live_small.jpg` 88 KB: signed PUT straight to Supabase → confirm → original + `.thumb.webp` (36 KB) + `.display.webp` (68 KB), `variants_state: ready`.
- `live_big.jpg` 7.4 MB: TUS (`POST /upload/resumable/sign` + PATCH) → confirm → thumb + display ready. Both are left in the stage gallery as live fixtures.

## System Health
"Supabase storage: connected · 0.01 GB used of 100.00 GB plan (0 %)", Media folder: preview, migration: done · 53 copied and verified · 0 missing. Bands: amber ≥ 70 GB, red ≥ 90 GB (test `test_plan_bands_follow_the_configured_plan`).

## Folder split (shared project)
Tests: `test_media_folder_from_public_url_only`, `test_shared_project_keys_split_preview_and_prod_folders` (preview host → `preview/…`, `erp.kkt.in` → `prod/…`).
Log: preview start-up `[3SB] media folder: preview (from ERP_PUBLIC_URL) · supabase on`; with `ERP_PUBLIC_URL=https://erp.kkt.in` the same code prints `media folder: prod`, sample path `prod/c1/photo/…`.

## Full suite with live keys loaded
1148 passed, 1 failed (tester residue, see R1 report). **0 real Supabase writes**: census before = after (27 objects, 11,078,583 B), newest real ledger row 10:32:37 (the browser upload).
