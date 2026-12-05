# Phase 3S — File & media storage: report

Code: `5333ed8` … `4a7bb30` (product final `f386a6a`). Requirements REQ-464…471, journeys JRN-261…265.

## What was built

| REQ | Where | What |
|---|---|---|
| 464 ledger | `storage.py` `_put` / `_put_stream` (the only two writers; `put_object`, `put_stream`, resumable parts, files router, documents, project photos, CMS, support, portal, brochures/exports, variants and backups all go through them) | Every write appends one `storage_ledger` row: path, bytes, purpose, content type, sha256, `real` (true = Emergent storage), `store` (real / test), `by` (user from the request, else `system`), created at. Purposes from the key prefix: kyc, document, photo, upload, upload-part, generated, backup. Q-74 is guarded by `test_no_write_path_bypasses_the_storage_module`, which fails if any module except `storage.py` talks to the object store. |
| 465 System Health | `routers/ops.py` `file_storage_status` → `/api/admin/ops.file_storage`; UI `components/common/FileStorage.jsx` | "File storage used: X of 5 GB (Y %)", with a breakdown by purpose plus the "before 3S (estimate)" line. Amber at ≥ 70 % and red at ≥ 90 %. |
| 466 ≥ 95 % | `storage._check_quota` | Only on the real store: at ≥ 95 % (ledger + before-3S, cached 30 s), `backup` and `generated` writes raise `StorageFull`. KYC, document, photo and upload writes are never refused. The System Health line says "backups and re-generated copies paused; uploads still work". |
| 467 no test writes | `tools/fake_storage.py` (local HTTP stand-in with the same `/init`, `/objects/…` API, run as a detached process on 127.0.0.1:8095); `tests/conftest.py` sets `KKT_STORAGE_URL` to it and `KKT_STORAGE_GUARD=1` for the test process and the private backends | There are three guards. (1) `storage._guard` refuses the real URL whenever the guard is on. The one exception is a single ≤ 1 KB write, allowed only with `KKT_STORAGE_SMOKE=1`. (2) The conftest request hook fails any test that calls `/objstore/` on a non-local host. (3) `pytest_sessionfinish` counts `storage_ledger{real:true}` in the test DB and fails the run if it is above 0. The QA tools that start backends (`db_audit_drills`) call `fake_storage.use_fake()`. |
| 468 backup policy | `tools/backup.py` `offsite_policy` / `next_offsite` / `offsite_if_due`; Start fresh in `routers/admin.py`; manual `POST /api/admin/ops/offsite-copy` | `OFFSITE_BACKUP_SCHEDULE=weekly|manual`. The default is manual when `DEMO_AUTO_REFRESH` is on (preview) and weekly otherwise (production). The nightly job copies only when a copy is due (last copy + 7 days). Start fresh always tries a copy. Any copy is skipped if the archive sha256 equals the last copy's, or if storage is ≥ 95 %. System Health shows the policy, the last copy and the next one. |
| 469 dedupe | `routers/files.py` complete upload → `storage.find_by_hash` | Same content gives the same object: the second file record links the existing key and writes nothing. Resumable parts (`upload-part`) are never a dedupe target. A first version did match them; that bug was caught by `test_corrupt_image_does_not_stop_variant_batch`, because parts are deleted after completion. |
| 470 photos | `routers/files.py` `_fit_photo` (uploads) and `fit_photo_bytes` (project photos) | If the long side is over 2,560 px, the photo is EXIF-rotated, resized and saved as JPEG q85 (WebP stays WebP). The original is kept if it is already within the limit or if the re-encode isn't smaller. PDFs and other documents are stored as uploaded. |
| 471 estimate | `tools/storage_estimate.py --seed`; startup seeds `settings.storage_before_3s` once (`$setOnInsert`) | See below. |

Storage keys for new uploads are now set by kind (`kyc/`, `photos/`, `files/`), so the breakdown can separate KYC from photos. Existing keys are unchanged; files are not moved.

## How much was written before 3S (REQ-471)

| Source | Bytes | Evidence |
|---|---|---|
| Off-cluster backup copies recorded | 558.6 MB (6 copies, avg 88.8 MB) | `job_runs` BACKUP `result.offsite` in every local DB, de-duplicated by key |
| Uploads and photos still referenced | 10.6 MB | `construction_photos` / `files` / `uploads`; the same seed objects appear in every DB and are counted once |
| Test-suite uploads in logged full runs | 0 | The 200 MB resumable test was added in `7b2a2b5` (2026-11-20 12:22:33). No logged full run (> 900 passed) is newer than that, and the iter21 / cost-gate runs used file lists without `test_phase_j4_files.py`. |
| **Evidenced total, seeded as "before 3S"** | **569 MB (≈ 11 % of 5 GB)** | `settings.storage_before_3s` |

Not evidenced: focused runs of `test_phase_j4_files.py` before 3S. Each one wrote about 440 MB to the real store (40 × 5 MB parts plus the 200 MB file plus small files), and quiet-mode logs don't record them. An earlier draft multiplied 16 old full-run logs by 440 MB and got about 8 GB. That figure was wrong: all 16 logs predate the 200 MB test, and four of them are copies of one run. **The platform's own usage figure is the only exact number.** If support can give it, set `storage_before_3s` to (platform figure − ledger total).

## Found on the way (not 3S, fixed)

- **Nightly demo refresh broken since 3J iteration 21.** `tools/story_seed.py:711` paid the P5 share by UPI one time in three. The iteration-21 rule (only P5 mode settles P5 bills) now rejects that with `SHARE_MISMATCH`. The 21:30 refresh failed and left the preview half-seeded: 9 bookings, story marker unset, and the suite refused to start. Fixed with the same random draw (`["CASH", "CASH", "CASH"]`, so the story doesn't change), and the preview was rebuilt with the routine reseed (82 bookings, marker set). My earlier message to root ("nightly refresh isn't affected") was about the cost gate and missed this.
- The conftest legacy-body adapter now adds a discount only when the test gives a discount reason. Before, on an already-costed flat, it invented one and the KYC booking test failed.

## TIGRIS_* variables

These are not used. `TIGRIS_ENDPOINT=http://localhost:8085` isn't running in this pod, and the universal-key objstore path already works in preview and production. I found no reason to switch.

## Note for later

Real objects can't be deleted, so resumable parts (5 MB each) stay in the store after `complete`. That makes a resumable upload cost about 2× its size, and the ledger shows those parts as `upload-part`. A future option: single-PUT for files ≤ 25 MB, or keep the parts on local disk.

## QA tools on the v2 price card (item 6)

`story_s3`, `db_audit_drills`, `loadtest_journeys` and `demo_3e` now cost the flat (`PUT /flat-cost/{id}`) and book on the `price` card. Results: see "Gates".

## Gates

Final product code is `f386a6a`; later commits change only tests and tools (`f1cd633`, `fe7717c`, `4a7bb30`).

| Gate | Result |
|---|---|
| Affected files (16), standalone | 66 passed, 1 skipped |
| Affected files (16), replica set (`KKT_TXN_STRICT=1`) | 66 passed, 1 skipped |
| **Full suite, standalone, real-storage guard on** (`fe7717c`) | **1,077 passed, 10 skipped, 0 failed**: `[3S] real File & media storage writes this suite: 0` |
| Tieout, preview | exit 0: 517 PASS, 0 FAIL |
| `yarn preview:build` + `check_served_bundle.sh` | Compiled; served `main.eac8a2ba.js` OK |
| System Health (screenshot, preview) | "File storage used: 0.53 of 5.00 GB (10.6 %)", "before 3S (estimate)" line, "Off-cluster copy (by hand): last 21/11 9:30 pm · 91.1 MB · next by hand (preview)" |
| QA tools on a scratch copy + fake storage (`run_tools.sh`) | `story_s3` 0 · `demo_3e` 0 (booked fresh on v2 after the scratch `Demo:` waivers were renamed) · `loadtest_journeys` 0 · `db_audit_drills` setup/races/teardown 0 · real writes 0 |

Full-suite history, honestly: it took five reruns to reach 0 failures. None of the failures came from the 3S product code. They were:
- gate leftovers: the new route and error code needed registering (permission matrix, OpenAPI snapshot, `NO_BACKUP`), plus 3J files that never went through the full gates (format, long lines, StartFresh `why`, the old-model tool's password literal);
- the legacy-body test adapter inventing a discount on already-costed flats;
- the seed photos in the preview snapshot that exist only in real storage (the fake now serves a placeholder for `seed-*` images only);
- the txn-runner test inheriting a Motor client bound to another worker's closed loop, then leaving raw bookings that made the integrity report / ledger reconcile return 500;
- two tests whose flat or booking pages overflowed after the rebuild.

**Count correction for 3J:** the 3J report's "1,967 passed" summed every `N passed` line in the chunk logs, and each chunk log has 2–5 of them (appended reruns). One real pass of `tests/` is about 1,087 tests.

Load test (10 → 30 VUs, 1 min each): 2,485/2,485 checks at 30 VUs. At 10 VUs, 1 of 80 journeys read the booking ledger right after posting its P5 payment and saw 0 raised / 0 received. The backend logged no 5xx, the rebuild is synchronous, and the bookings have their rows now. **Open, not reproduced**: this should be looked at in the next gate (possibly a read during the read-model refresh).

For the v2 card, the load test now (a) puts the club charge on the flat's cost card as an other-cost line and (b) starts its plans at the BOOKING stage. Under v2, other costs are part of the price and only the plan raises bills, so without a booking instalment nothing is billed at booking (the old `bill_raised > 0` check failed on 224 of 290 bookings).
