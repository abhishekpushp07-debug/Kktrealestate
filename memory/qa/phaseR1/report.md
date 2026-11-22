# Phase R1 — Universal reports · QA report (22 Nov 2026)

Status: built, gates run, `UNIVERSAL_READY = true` (hub shows "Universal · first"; `/reports/universal` live in the served bundle).
Awaiting independent tester.

## Pre-R1 fixes (commit edf0524)
- **Outstanding by customer is now stable.** The unit label came from whichever booking Mongo returned first. Bookings are now read sorted by booking number.
  Medium equivalence vs ecac28c: the only difference is the unit label on customers with more than one booking (442 rows, same rows and totals).
  Medium equivalence vs edf0524: 0 differences (all IDENTICAL).
- **12 construction-photo 404s.** Cause: the ERP page loaded photos from `/api/public/media/photo/…`. That route returns 404 for every photo while the public site and portal are parked (`PUBLIC_SURFACES_ENABLED` off).
  The photo files were fine (`seed-1.jpg` 296 KB readable).
  Fix: the ERP photo list now returns `erp_url`, a signed link valid 10 minutes that works with surfaces parked: `/api/photos/{id}/img?exp&sig`. Hidden photos stay staff-only; the public route is unchanged.
  A record whose file is gone now returns `404 PHOTO_SOURCE_MISSING`, and Supabase migration reports it as `missing source` once, with no crash or retry loop (tests in `test_construction_photo_link.py`).
  **Note:** the first view generated 12 small thumbnails (WebP, a few KB each) that did not exist yet. These were real Emergent writes, recorded in the storage ledger. Later views are reads only.
- **Medium receipt gaps** `2526/29264` and `2627/50370`: both neighbours are `remarks: "volume"` payments posted on 21 Nov ~09:54 by `tools/volume_seed.py`, which logs "payment failed" and continues. These are refused seed posts from before the fix.
  Registered in `kkt_medium.number_skips` as test-data origin with the evidence. Medium gap check: `[]`.

## R1 gates
| Gate | Result |
|---|---|
| Ruff (R1 files) | 0 apart from 18 × B008 (FastAPI `Depends` in defaults, used across the repo: payments.py has 36) |
| ESLint (`yarn lint`, whole src) | 0 |
| OpenAPI regen / permission routes | 572 paths · 425 routes, 0 unmapped |
| R1 tests `test_phase_r1.py` | 15 pass (ties, Regular+Family=All, Σtower=project=company, no negative due, dues floors, method ties, PDF reuse/fonts ₹ ✓/page scan, xlsx frozen headers, restart → stopped, disk guard < 1.5 GB → 507 DISK_LOW, cap 3 → 429 BOOKS_BUSY, no File-storage writes, saved views, permissions) |
| Tie-out (18 laws: book KPIs ↔ Customer status / Outstanding / Inventory status, family split, Σ projects, no negative due, built-in ties) | preview ✓ · medium ✓ · volume ✓ (`tieout_r1.jsonl`) |
| Equivalence medium vs edf0524 | 0 diffs |
| Full standalone | 1127 passed, 2 failed, 12 skipped. Both failures are fixed and pass when re-run alone: (a) the timing test failed under `-n 2` suite load and now runs as an idle gate; (b) `test_startup_idempotent_on_pre_phase7_db` failed on the tester's fixtures BK-2627-3261/3262, which have no plan or snapshot in the source data, so the test now excludes source bookings without a plan. The full suite was not re-run after these fixes. |
| Affected files, replica-set strict | 59 passed, 1 skipped (timing gate) — `affected_rs_2.log` |
| ≤ 300 ms (four reports + every section, best of 3) | preview max 30 ms · volume max 289 ms (`perf_r1.jsonl`) |
| Q-81 book time / peak RSS | preview PDF 95 pp 0.66 s 118 MB · volume whole-project PDF **1,514 pp 8.1 s 244 MB** · volume xlsx 0.84 s 173 MB |
| Q-82 page scan (header, footer, page no., no "cash", no empty page) | preview 95/95 · volume 1514/1514, 11 bookmarks, 0 problems |
| PNG inspection | `png_preview/`, `png_volume/`. Customer-page tables fixed: single-row tables were misaligned, now full width with right-aligned columns |
| Screens | hub, Universal dark + light, 4 reports, 390 px mobile. Fixed: stale report data crashed on report switch; form fields inside the ivory cards; chart legend |
| Bundle / served | rebuilt 09:00; served bundle shows the Universal hub entry and page; bundle secret scan clean |

## Not done / open
- Supabase real-project smoke: keys still not set (unchanged from 3SB).
- Full standalone suite not re-run after the two test fixes; each passes alone.


## Fix round 2 — independent tester iteration 26 (4 passed / 9 failed)
| Finding | Cause | Fix | Guard |
|---|---|---|---|
| JRN-285/287 download 401 (HIGH) | plain `<a href>` to `/books/{id}/file`, so no Bearer token was sent | the status call returns a signed `download_url` (10 min, HMAC); the button fetches a fresh one on each click; `/file` still needs the token | `test_book_download_is_a_short_lived_signed_link`, screen `test_pdf_book_downloads_in_the_browser` |
| JRN-279 heat all "—" (HIGH) | engine band keys `b_0_30…b_90_plus` did not exist on customer-status rows (`band_0_30…band_90p`), so every band summed to 0 | the engine uses the customer-status keys (the same `ageing_bands` as outstanding-v2) | new tie laws: bands per booking = outstanding-v2, Σ bands per tower = outstanding overdue, Σ bands = overdue KPI; screen test checks the heat has ₹ cells |
| JRN-278 hub 5 tiles | presets existed only inside the builder | 5 book tiles → `/reports/universal?preset=…` | screen test: 10 tiles, preset opens with code R1-FINA |
| JRN-280 no Flat type | not built | engine filter (flat type code prefix), meta `flat_types`, UI select, scope sentence | API tie to outstanding-v2 + screen test |
| JRN-281 KPI not clickable | plain div | every money KPI card is a button → `/universal/drill` dialog, rows sum = card, rows open the booking | API test over every money KPI, screen test |
| JRN-287 Finance Excel 4 sheets | the workbook only wrote some sections | one sheet per selected section (`book.sheet_names`) | parametrised test for all 5 presets |
| Low: code, order, controls | the run request sent sections without the preset; Ties was rendered after the map | code shown in the scope line; sections in meta order; Select all / Clear / Open on screen | screen test |

### Why the first report said "almost every check passed"
My gates checked engine totals against existing reports, but only at the KPI level. None of the 18 laws compared the ageing bands, and the KPI overdue figure comes from a different field than the bands, so the wrong band keys were never caught. Excel was checked for "≥ 3 sheets", not "one per section". The download was tested with a Bearer token, which a browser link does not send. The screenshots showed the page but never clicked a KPI, downloaded a file or checked the hub tile count. The new laws and the browser screen tests (`tests/test_r1_screens.py`, Chromium on the served bundle) now cover each of these.

### Round-2 gates (after the fixes)
- Full standalone (`full_sa_5.log`): **1148 passed, 1 failed, 13 skipped**. The one failure is `test_hard_purge_refuses_real_data`: the purge dry-run finds tester residue from iteration 26, `CUST-2627-7891` "QA tscheck tscheck-r1-286 9225" (customer without a booking, created 09:37:40). Not deleted, waiting for root's word.
- Replica-set strict, affected files including the browser screen tests: 80 passed, 1 skipped (timing test, run separately).
- Idle timing gate: pass. Tie-out on preview, medium and volume: 32 laws each, all pass (`tieout_r1.jsonl` regenerated by `tools/r1_tieout.py`).
- Browser screen tests (`tests/test_r1_screens.py`): 6 pass on the served bundle.
