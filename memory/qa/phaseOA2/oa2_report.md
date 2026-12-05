# phase-oa2: owner app pipeline + first 5 reports (FIN-1, FIN-2, FIN-3, INV-1, PRJ-1)

This work is on branch `oa2`, stacked on `phase-oa1`. It is not merged. `/app` main (frozen at `phase-release-7`) was not touched.
All runs used lab copies (`kkt_oa2_*`, `kkt_golden_*`, `kkt_test`, scratch in `/var/lib/kkt_lab` and `/root/oa2`). They never used the preview DB.

## Result: PASS on every journey, with 2 Must misses on speed (Q-243 FIN-3 cold, Q-248 on 1 worker)

| | Must | Plan |
|---|---|---|
| Q-241 figures = website | met (0) | met |
| Q-242 P5 privacy | met (0) | met |
| Q-243 report speed | **MISSED: FIN-3 cold**, in both gate runs (the other 4 reports pass). Warm passes. | warm met |
| Q-244 page size | met | met (≤ 60 KB) |
| Q-245 isolation | met (0) | met |
| Q-246 KKT unchanged | met (0, after a re-run, see below) | met |
| Q-247 website speed | met | **missed** (not 0 %) |
| Q-248 load | **MISSED on 1 worker** (+16.5 %). Met on 2 workers (+2.8 %). | met on 2 workers only |

Gate: `/root/oa2/gate3` (script `/root/oa2/oa2_gate_run3.sh`, branch commit 8e59e47). It ended "OA2 GATE DONE 10:27:27" (`steps.txt`). The small evidence files are copied into this folder.

## Journeys JRN-649…664
The lab is `lab.json`: 14 / 14 checks, "FAILED: none". JRN-656 is in `tieout.json`, JRN-660 in `browser.json` + `shots/`, and JRN-664 in the gate steps.

| Journey | Result | What was seen | Evidence |
|---|---|---|---|
| JRN-649 | PASS | The catalog lists exactly fin-1, fin-2, fin-3, inv-1, prj-1, with p5 true. Full company lists (5 projects, 9 towers) and the company. | `lab.json` |
| JRN-650 | PASS | FIN-1 with no filters, with two projects and at tower level. Each has the envelope (as_of, filters_applied, level, paging) and matches_website true, and its figures are the website's. | `lab.json` |
| JRN-651 | PASS | FIN-2 (a period), FIN-3, INV-1 and PRJ-1 give the website's figures, with matches_website true. | `lab.json` |
| JRN-652 | PASS | A P5-less person gets p5 false. No P5 key, label or word appears in the catalog or any answer, and the figures equal that person's website figures. | `lab.json`, `tieout.json` |
| JRN-653 | PASS | The sales role gets FIN-3 → 403 `NOT_ALLOWED`, and FIN-3 is not in its catalog. | `lab.json` |
| JRN-654 | PASS | cus-1 and xyz → 404 `REPORT_NOT_FOUND`. | `lab.json` |
| JRN-655 | PASS | Another company's project, an unknown project, a filter the report does not have, or a bad date → 422 `BAD_FILTER`, and nothing is shown. | `lab.json` |
| JRN-656 | PASS | INV-1 at flat level, paged on the volume copy for 4 persons: 7 / 45 / 45 / 40 pages. Max page 59,191 B. Rows equal the website's (301 / 2166 / 2166 / 2166), and the last page has next = null. | `tieout.json` → `inv1_flat` |
| JRN-657 | PASS | The second call came from the cache: same generated_at, 32 ms → 8 ms. After a website receipt, the next answer was fresh and equalled the website (37,954,369,100 → 37,954,492,500). | `lab.json` |
| JRN-658 | PASS | 150 calls in a minute: 120 served, 30 got 429 `SLOW_DOWN` with Retry-After. | `lab.json` |
| JRN-659 | PASS | health with no key → `{ok, server_time, min_app_version}` and nothing else. | `lab.json` |
| JRN-660 | PASS | The Owner sees 5 rows ✓ with ms and no error, at 1440 px and 360 px with no sideways scroll. Super Admin sees the same 5 ✓. Accounts and TS7101 get no card in the browser. Other roles get 403 from the API. | `browser.json`, `shots/`, `lab.json` |
| JRN-661 | PASS | The right PIN → `{ok:true}`. 5 wrong PINs → `{ok:false}` each. After that the right PIN is refused too, and the B3 lock is set. | `lab.json` |
| JRN-662 | PASS | FIN-1 ×3 within 3 minutes and FIN-2 once gave one row each: "Owner app report viewed · FIN-1 / FIN-2", with the person and device last 4. Both rows show in Global History. | `lab.json` |
| JRN-663 | PASS | Another company → 404 on 3 / 3 calls, and a revoked key → 401 `LINK_REVOKED`. Note: another company cannot get a device key (its link already answers 404, OA1 JRN-644), so it was called with that company's session. | `lab.json`, `proof.md` |
| JRN-664 | PASS | Docs check "docs match the code" (`docs_check.txt`). The test_oa0_docs and test_oa2 suites passed in both modes. Harness 0 and FIN 0 with control (Q-246), Q-96 IDENTICAL, isolation 0 leaks with cache A→B→A ok (Q-245). Speed is within Must for Q-247, but not for Q-243 / Q-248, see below. | see Q rows |

## Quality requirements Q-241…248

**Q-241: figures match the website. PASS (0)**
- 200 combos (5 reports × 4 persons × 10 filter sets) and 2,392 calls on the volume copy: **0 differences**, 0 matches_website false, 0 status mismatches.
- The 4 persons: Owner; Super Admin; a P5-less accounts role (given INV-1 in the lab so that every person opens all 5 reports); a project-scoped partner.
- The checker works: comparing the Owner's website answer with the accounts person's app answer gives 35 leaf differences, so it does catch real differences.
- Evidence: `tieout.json`.

**Q-242: P5 privacy. PASS (0 hits)**
- A recursive scan of every Q-241 answer to the P5-less person, plus their catalog: 0 hits. The catalog says p5 = false.
- The scan also looked for the real P5 amounts.
- One flat is literally numbered "P5". That flat number was set aside from the word scan (`flat_numbers_set_aside`).
- Evidence: `tieout.json`.

**Q-243: report speed, p95 ms, 20 calls each. MUST MISSED for FIN-3 cold**

| Report | Website p95 (W1 / W2) | App cold p95 (W1 / W2) | Must: cold ≤ website + 100 | App warm p95 (W1 / W2) |
|---|---|---|---|---|
| FIN-1 | 228.1 / 229.4 | 232.5 / 235.5 | ok | 12.0 / 11.9 |
| FIN-2 | 2140.4 / 2095.8 | 563.9 / 554.9 | ok | 10.7 / 11.5 |
| FIN-3 | 722.3 / 718.4 | **1157.9 / 835.1** | **✗** (limit 822.3 / 818.4) | 13.2 / 10.7 |
| INV-1 | 450.4 / 454.5 | 54.6 / 52.6 | ok | 11.2 / 10.8 |
| PRJ-1 | 427.3 / 401.3 | 417.6 / 403.8 | ok | 12.7 / 11.8 |

- **Warm:** the worst is 13.2 ms, so Must (≤ 50) and Plan (≤ 20) are both met.
- **FIN-3 cold missed the Must in the gate:** by 336 ms on 1 worker and 17 ms on 2 workers.
- **Earlier runs on the same volume copy passed FIN-3 cold:**
  - `q243_earlier/speed6_w1.json`: 733.1 vs 736.0;
  - `q243_earlier/speed7_w2.json`: 724.8 vs 728.9.
  - So the FIN-3 cold build sits close to the website's own time and sometimes goes over it.
- The diagnosis scripts (`/root/oa2/fin3_cold.py`, `q243_diag.py`, `prof_warm.py`) exist, but no fix was made in this phase. **Open item.**
- Evidence: `oa2_speed_w1.json`, `oa2_speed_w2.json` → `q243` (`PASS_q243: false` in both).

**Q-244: page size. PASS, Plan met**
- The largest page is 59,348 B before gzip. 0 pages over 100 KB and 0 over 60 KB.
- Evidence: `tieout.json`.

**Q-245: isolation proof. PASS (0)**
- 386 GET routes, 100 % coverage, **0 leaks, 0 5xx**.
- 1,960 / 1,960 cross-company id writes → 0 2xx.
- Report caches A→B→A: 40 routes, 0 changed.
- **Owner-app cache A→B→A:** 66 calls; A changed 0, B saw A 0, B had 0 P5 keys. TS7101 / TS7202 got 404.
- `openapi.json` answers 200 (744,202 B).
- Evidence: `proof.md`, `proof.json`, `openapi.txt`.

**Q-246: KKT unchanged vs phase-oa1. PASS (0), after a harness re-run**

KKT harness:
- **First run in the gate (`golden_gate3.log`):** 1 difference, `book:company.pdf: missing in new`. That dump had 383 responses: the company PDF book request was not answered 200/202, so the dump skipped it. OA2 does not touch `routers/universal.py` or books.
- **Re-run at 16:04–16:08 UTC:**
  - It used a fresh phase-oa1 base, then OA2, then the OA1-vs-OA1 control.
  - Result: **384 vs 384 responses, 0 differences, 0 added fields** (`golden_rerun.log`). The control also has 0 (`golden_rerun_control.log`).
  - The same diff with the noise list switched off also gives **0 differences** (`golden_rerun_nonoise.log`).
- **Harness weakness found:** in `record`, the second calibration dump does not refresh `base2.json.gz`, which is still from 2026-12-04. So the noise list was built against an old file and skips `/api/bootstrap.permissions`, among others. The noise-off diff above covers this.
- **A re-run against the old 09:07 base is not valid:** it showed 14 `lead-ageing` age/idle_days +1 differences. Those come from the clock between the two dumps, not from the code (`golden_rerun_stale_base.log`).

Other checks:

| Check | Result | Evidence |
|---|---|---|
| FIN, 396 responses | **0 differences, 0 added fields**. Control: 0. | `fin_golden.log`, `fin_control.log` |
| Q-96 | IDENTICAL in both suite modes | `suites/*_q96_after.json` |
| Live-like boot | q96_identical true, 0 unintended writes (`release6_unintended_writes: []`) | `oa2_boot.json` |

In the boot, the extra writes over Release 7 are owner_app_links indexes, the `ownerapp.phone.link` permission and the Super Admin role. All three are expected (`boot_expected.json`).

**Q-247: website speed vs phase-oa1, interleaved, 3 runs. Must met, Plan missed**

| Screen | p50 % (runs 1/2/3) | p95 % (runs 1/2/3) |
|---|---|---|
| bookings list | +0.2 / -0.0 / +0.7 | +1.7 / +1.3 / 0.0 |
| booking detail | +2.1 / +0.6 / +1.6 | +6.5 / +3.3 / +8.3 |
| project page | +2.4 / +0.8 / +4.8 | +6.7 / +0.2 / +8.5 |
| inventory grid | -0.5 / +0.2 / +0.9 | -5.9 / +8.7 / -0.5 |
| Home | +5.4 / +1.5 / -3.3 | +0.6 / +0.5 / -1.6 |
| reports hub | -3.3 / +0.1 / -1.3 | -4.4 / -1.3 / +0.4 |
| booking wizard grid | +7.8 / +3.6 / -3.7 | **+44.7** / +0.8 / -22.5 |
| sign-in | -0.1 / -0.0 / 0.0 | +0.1 / -0.1 / -0.4 |

- No screen is over +10 % in 2 of 3 runs, so the Must is met. 0 errors.
- The Plan (0 %) is not met: there are small positive changes, and the wizard p95 was +44.7 % in run 1 only. The wizard p95 is noisy in the same way as in OA1.
- Evidence: `speed1.json`, `speed2.json`, `speed3.json`.

**Q-248: website p95 under 20 devices × 60 report calls a minute. MUST MISSED on 1 worker**

| Workers | Website p95 change, all screens | Same-rate website-load control | Must ≤ +15 % | Plan ≤ +5 % |
|---|---|---|---|---|
| 1 | **+16.5 %** (49.2 → 57.3 ms) | +2011 % | **✗** | ✗ |
| 2 | +2.8 % (49.6 → 51.0 ms) | +80 % | ✓ | ✓ |

- The control is the same number of website report calls instead of app calls. It shows the app load is much lighter than the same website load.
- On 1 worker, several single screens rose more: booking detail +332 %, Home +296 %. On 2 workers, booking detail rose +90 % and the wizard +244 %, on small bases (8–12 ms).
- All 3,180 load calls answered 200.
- **Open item for 1 worker.**
- Evidence: `oa2_speed_w1.json`, `oa2_speed_w2.json` → `q248`.

## Suites (Q-96 inside), both modes
| Mode | Shard 1 | Shard 2 | Shard 3 | Shard 4 | Q-96 |
|---|---|---|---|---|---|
| standalone | 423 passed | 1 failed, 439 passed | 302 passed | 447 passed | IDENTICAL |
| replica set | 423 passed | 1 failed, 439 passed | 304 passed | 447 passed | IDENTICAL |

The only failure in each mode is `tests/test_connection_matrix.py::test_connection_matrix_all_green` (`suites/*_shard_2_failure.txt`).
- **What failed:** 2 red cells, in "waiver rejected" × home_trends and × status_counters. Bookings went 41 → 42 and tower_bookings 20 → 21 during that window. A waiver rejection creates no booking, so something else wrote a booking inside the measuring window.
- **Not OA2:**
  - The matrix surfaces do not include the owner-app routes.
  - The owner-app routes are read-only: history and cache only, REQ-1164.
- **In isolation it passes:** the test alone, the gate's way (lab source `kkt_oa2_src` → `kkt_test`), passed: 1 passed in 254.9 s, **780 / 780 green** (`connection_matrix_isolated.log`, `connection_matrix_isolated_head.md`).
- **Full shard 2:** a full standalone shard-2 run at 08:22 UTC passed it too: 440 passed (`suites/sa_shard_2_diag_0822.txt`).
- **Treated as the known timing flake. Not fixed here.** The regenerated `memory/qa/phase2/connection_matrix.md` (778 green / 2 red from the gate run) was restored and not committed.

## Open items (not done in OA2)
1. **Q-243:** the FIN-3 cold build runs up to +336 ms over the Must limit on 1 worker and +17 ms on 2 workers.
2. **Q-248:** the 1-worker website p95 rises +16.5 %, over the +15 % Must.
3. **Q-247 Plan:** the wizard grid p95 is noisy. The Must is met.
4. **Harness `record`:** the second calibration dump does not write `base2.json.gz`, so the noise list is built against an old file. Mitigated here by the noise-off diff.
5. **Connection-matrix flake:** a booking written inside the "waiver rejected" window. The source is not found yet.
