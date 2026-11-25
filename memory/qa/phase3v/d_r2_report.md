# Phase 3V-D r2 report (tester iteration 40 + root's r2 list)

Base for the golden comparison: `phase-3v-d-r1` (`aadd846`). Gate outputs are in `memory/qa/phase3v/d_r2/`.

## Changes
1. **Merged `wip/3v-d-r2`.** A portal session or a valid signed link on the allowed host now verifies the site, as a fallback to the self-check, alongside the staff path. System Health → Storage shows the "Routing" line: how it came on, or why it is off, including the self-check error.
2. **Stage gallery HEIC (minor bug).** FileGallery now polls every row whose `variants_state` is `pending`, including HEIC rows that list as files until their JPEG exists. It stops when no row is pending, or after 30 polls (2 s apart). A HEIC therefore turns into an image thumb without a reload.
3. **Q-126 Test storage time.**
   - Changes:
     - `supa.warm()` opens the pooled HTTP/2 connection with a bare GET on `/storage/v1/version`. It sends no key and touches no storage.
     - It runs after every switch-on, and `keep_warm()` repeats it every 90 s on every copy. `keepalive_expiry` went from 30 s to 120 s.
     - The Test storage round now runs read and sign in parallel.
     - The in-line host wake for a rightful request retries after 1 s; background attempts keep 10 s. Before this, a self-check made before the server was listening blocked the first file open for 10 s.
   - Measured on the preview, three restarts each:

   | Case | Routing on after login | First Test storage (server ms / wall) |
   |---|---|---|
   | Waited until routing was on | 0.5–2.0 s | 2399 / 2.5 s, 2773 / 2.9 s, 2905 / 3.0 s: ≤ 4 s ✓ |
   | Clicked within the first ~2 s of the restart (routing still waking) | n/a | 4.8–5.0 s |

   - In the second case the time includes waking routing at start-up: host proof plus bucket check, about 2.5 s. With the old code the same case was 5.5–5.7 s.
4. **Missing prod-simulation test, added.** On a fresh copy whose self-check can't reach its URL, the first request is a signed file link on the host. Result: 200 with the exact bytes, and the log shows "site verified (signed link on host)".
   - The r1/r2 prod-sim set now has 10 tests, all passing, run 3/3.
5. **Tester residue purged (audited `tester.residue_purged`).**
   - Removed:
     - 8 `tscheck 3v…` customers, via `purge_tester`;
     - 2 portal SRs `tscheck 3v…` on Priya Verma's booking;
     - 4 `tscheck_cms.jpg` CMS media;
     - 15 `tscheck` files (logos, KYC and SR attachments; the company logo was never set to one of them);
     - 2 documents.
   - The gates then surfaced the iteration-40 HEIC construction photos (2) and their 2 stage files. The test snapshot pointed at real preview objects, so `test_phase_5::test_construction_and_hidden` got 404. These were purged too, and the gates were rerun.
   - Every object no record points at was discarded. 0 `tscheck` records are left.
   - One Emergent object can't be deleted because the gateway answers 405. It is listed by the nightly report.

## Gates (final run on `5bee3fa`)
| Gate | Result |
|---|---|
| S8 golden vs `aadd846` | 302 responses, 0 differences, 0 added fields |
| Tie-out | 0 failed |
| oldmodel | 8/8 |
| Q-96 (main gates and RS step) | IDENTICAL both times |
| CI build | CLEAN |
| Standalone suite | 1308 passed, 13 skipped, 1 failed: the known `test_phase3f_engine::test_f5_project_statement_needs_project` |
| Replica-set suite (own step) | 1311 passed, 10 skipped, the same 1 known failure |
| Peak memory (cgroup) | total 8192 MB, anon 8012 MB, oom_kill 0 |

The RS step comes within about 180 MB of the 8 GB limit (anon), so the next phase should not add parallelism.

## Files
- `backend/supa.py`
- `backend/server.py`
- `backend/services/media.py`
- `backend/services/storage_test.py`
- `backend/routers/portal.py`
- `backend/routers/files.py`
- `backend/routers/media.py`
- `backend/routers/support.py`
- `backend/tests/test_phase3v_d_r1.py`
- `frontend/src/components/common/FileGallery.jsx`
- `frontend/src/components/common/SupabaseStorage.jsx`
