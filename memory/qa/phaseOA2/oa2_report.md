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

---

# r1: the owner app never slows the website; FIN-3 cold within limit (phase-oa2-r1)

This section covers branch `oa2`: 8 r1 commits on top of phase-oa2 plus the lab commit made in this finish. Main was not touched.
- **Docs:** [phaseOA2r1/requirement.md](../../product/phaseOA2r1/requirement.md) (REQ-1180…1189, Q-252…257) and [journeys.md](../../product/phaseOA2r1/journeys.md) (JRN-671…678).
- **Evidence:** `r1/` (the gate of 2026-12-06 10:09–11:12 UTC, before fork #3) and `r1/finish/` (the dropped-call check, the gate races and the keep-alive repro, run after fork #3 on 2026-12-06 13:36–14:10 UTC).
- **Lab copies only:** kkt_oa2_src / kkt_volume copies and a private mongod on overlay. test_database was never used.

## Result: Musts met, except one part of Q-255b, which is DEFERRED to pocket KA
- Q-252 and Q-253 are now met. These were the two OA2 Must misses, Q-248 and Q-243.
- **Q-255b:**
  - **MET for the 5xx / 429 shape:** 0 × 5xx reached any client, and every 429 is `SLOW_DOWN` with Retry-After.
  - **The "0 dropped calls" part is DEFERRED to pocket KA.** It is NOT a pass. 1 of 6 overload runs dropped 4 calls, caused by a uvicorn 0.25 keep-alive bug (see "Known platform issue" below).

| Q | Must | Result |
|---|---|---|
| Q-252 website p95 under 20 phones × 60/min | ≤ +15 % in 2 of 3 runs per worker count, none above +20 % | **MET.** 1 worker +13.0 / +13.5 / +13.9 %; 2 workers +3.8 / +4.3 / +4.8 %. Plan ≤ +5 % met on 2 workers only |
| Q-253 FIN-3 cold vs website p95 | ≤ website + 100 ms, 3 of 3 runs, both worker counts | **MET** in 6 of 6 runs. Plan (≤ website) is not met in 4 of 6 runs (by 1–20 ms) |
| Q-254 all 5 reports | cold ≤ website + 100 ms; warm ≤ 50 ms | **MET.** Warm 12.9–18.2 ms; Plan ≤ 20 ms met |
| Q-255a normal pace, 1–3 phones | 0 × 429 | **MET** (9 / 18 / 27 × 200, every answer matches_website) |
| Q-255b overload | 0 × 5xx; every 429 has Retry-After; (r1 finish) 0 dropped | **MET for 5xx / 429 shape; "0 dropped" DEFERRED to KA** (4 dropped in 1 of 6 runs) |
| Q-256 tie-out | 0 differences, 0 P5 hits | **MET.** 200 combos, 2,392 calls, 0 / 0; max page 59,295 B |
| Q-257 isolation / harness / website speed | 0 leaks; 0 unexplained differences; ≤ +10 % in 2 of 3 runs | **MET.** See the Q-257 notes below |

## What r1 built (owner-app code only; no website route or figure changed)
- **COLD gate.** `OWNER_APP_MAX_COLD` (default 2) caps cold engine builds per process. A request waits at most 5 s; the line `OWNER_APP_COLD_LINE` holds 20; after that it gets 429 `SLOW_DOWN` with Retry-After 5.
- **TURN gate.** `OWNER_APP_MAX_ACTIVE` (default 1) caps the owner-app calls worked on at once per process. A request waits at most 5 s; the line `OWNER_APP_LINE` holds 200; after that it gets 429.
  - This gate, not the cold cap, fixed Q-248 / Q-252. The 20 phones fire in lock-step bursts.
  - 1-worker website p95 change: +43 % with no gate, +19.6 % with 2 active, +10.4…14 % with 1 active.
- **Single-flight.** The ttlcache in-flight join builds each key once.
- **Website-fresh reuse (REQ-1187).** The website's own fresh Powerful cache is reused without taking a cold slot.
- **Device-key reuse.** A checked device key is reused for up to 30 s while the shared data stamp is unchanged. Revocation stays instant:
  - person active and company status are read fresh on every call;
  - there is no reuse for a person with a time-limited grant;
  - proved for 5 causes × both directions on 2 workers: the very next call on the other pid gets 401 LINK_REVOKED. This passed in `r1/r1_w2.json` and again in all 3 finish W2 runs (`r1/finish/w2_run*.json`).
- **DEVIATION (honest; REQ-1185 interpreted).** The async engine stays on the event loop, because Motor is loop-bound: a second loop in a thread fails with "attached to a different loop". Only shaping and paging run in `asyncio.to_thread`.
  - FIN-3 profile: engine 372–420 ms in-process; app shape + page ≤ 2.4 ms; HTTP cold ≈ website + 15 ms.
  - So the old Q-243 miss was the website engine's own cost plus noise.
- **Contract.** A "busy" note was added; `tools/owner_app_docs --check` is green.
- **No new required env var.** All the limits are optional.
- **Tests.** `tests/test_oa2r1_cold_gate.py`: 15 pass.
- **Tooling.**
  - golden.sh / fin_golden.sh `record` now refreshes base2 and the noise list (REQ-1189).
  - GOLDEN_DB copies a lab DB when the volume archive is missing.
  - `tools/lab/oa2r1_lab.py` now counts a dropped call as status 0 = failure; this edit is committed in this finish.

## Journeys
| Journey | Result | What was seen | Evidence |
|---|---|---|---|
| JRN-649 … JRN-655 | PASS | catalog, FIN-1/2/3, INV-1, PRJ-1 figures = website, P5-less person, the sales 403, 404 / 422 cases (OA2 lab re-run on r1 code, 14/14 checks) | `r1/lab.json`, `r1/lab.log` |
| JRN-656 | PASS | INV-1 flat level paged for 4 persons; max page 59,295 B; rows = website | `r1/tieout.json` |
| JRN-657 | PASS | second call from the cache; fresh after a website receipt | `r1/lab.json` |
| JRN-658 | PASS | 150 calls in a minute → 120 served, 30 × 429 SLOW_DOWN with Retry-After | `r1/lab.json` |
| JRN-659 | PASS | health without a key → only ok, server_time, min_app_version | `r1/lab.json` |
| JRN-660 | PASS | Report health ✓ for the Owner and Super Admin (API; the OA2 browser check is unchanged: no UI change in r1) | `r1/lab.json` |
| JRN-661 | PASS | unlock PIN right / 5 wrong / B3 lock | `r1/lab.json` |
| JRN-662 | PASS | one history row per report per 3 minutes | `r1/lab.json` |
| JRN-663 | PASS | another company 404; revoked key 401 LINK_REVOKED; isolation 0 leaks | `r1/lab.json`, `r1/proof.md` |
| JRN-664 | PASS | docs check "docs match the code"; owner-app suites + static gates (see Suites); harness / FIN 0 differences; isolation 0 | `r1/docs_check.txt`, `r1/finish/` |
| JRN-671 | PASS | Q-252: 1 worker +13.0 / +13.5 / +13.9 %; 2 workers +3.8 / +4.3 / +4.8 % (3,180 load calls per run, all 200, 0 reconnects) | `r1/speed/w*_run*.json` |
| JRN-672 | PASS | two phones, same key, same moment → one build (same generated_at), identical answers, matches_website, = website. Again in 3 of 3 1-worker finish runs | `r1/r1_lab.json`, `r1/finish/w1_run*.json` |
| JRN-673 | PASS for the 429 shape; "0 dropped" DEFERRED (KA) | overload: every 429 is SLOW_DOWN with Retry-After (max wait 5,022–5,446 ms); after Retry-After the phone gets 200; 4 dropped calls in w1_run1 (keep-alive issue) | `r1/finish/drops_summary.txt` |
| JRN-674 | PASS | 1 / 2 / 3 phones at normal pace: 0 × 429, matches_website on every answer (all 6 finish runs too) | `r1/r1_lab.json`, `r1/finish/` |
| JRN-675 | PASS | during every overload, all website calls (Home, Bookings, Receipts, booking detail, project, inventory, wizard grid, reports hub, website FIN-1) 2xx: 6,390 calls, 0 non-2xx, 0 × 429 | `r1/finish/drops_summary.txt` |
| JRN-676 | PASS | FIN-3 phone cold vs website p95 (ms), 1 worker: 848/828, 871/853, 882/862; 2 workers: 856/976, 871/870, 903/1014 → ≤ +100 ms 6/6; same figures (Q-256) | `r1/speed/` |
| JRN-677 | PASS | a receipt changes a due → phone FIN-3 shows the new due (fresh generated_at) and = website | `r1/r1_lab.json` |
| JRN-678 | PASS | Report health ✓ for all 5 with times (e.g. FIN-3 857.6 ms cold on the volume copy) | `r1/r1_lab.json`, `r1/finish/w1_run*.json` |

## Q-253 / Q-254 per report: p95 ms; app cold / website / app warm, 20 calls each
| Run | FIN-1 | FIN-2 | FIN-3 | INV-1 | PRJ-1 |
|---|---|---|---|---|---|
| w1 run 1 | 267 / 253 / 14.0 | 965 / 2085 / 13.6 | 848 / 828 / 12.9 | 63 / 510 / 13.6 | 497 / 512 / 13.5 |
| w1 run 2 | 260 / 257 / 13.4 | 707 / 2363 / 14.3 | 871 / 853 / 14.3 | 66 / 518 / 14.4 | 469 / 492 / 15.8 |
| w1 run 3 | 265 / 261 / 14.4 | 714 / 2340 / 15.2 | 882 / 862 / 14.3 | 66 / 513 / 16.0 | 490 / 500 / 15.6 |
| w2 run 1 | 275 / 274 / 18.2 | 1462 / 2769 / 15.4 | 856 / 976 / 14.6 | 66 / 512 / 13.6 | 481 / 495 / 15.3 |
| w2 run 2 | 260 / 257 / 13.5 | 712 / 2387 / 14.6 | 871 / 870 / 13.9 | 65 / 500 / 15.0 | 516 / 489 / 13.3 |
| w2 run 3 | 267 / 262 / 14.8 | 688 / 2370 / 15.4 | 903 / 1014 / 16.7 | 72 / 506 / 14.5 | 519 / 566 / 16.4 |

Every run passed Q-243/253 (`PASS_q243: true`). These runs came after the revocation change (414289f). The runs before it are in `r1/speed_pre_rv/`: 1 worker +13.8 / +13.9 / +14.6 %.

## Q-257 (protect unchanged)
| Check | Result | Evidence |
|---|---|---|
| Isolation proof | 386 GET routes, coverage 100 %, 0 leaks, 0 5xx; report caches A→B→A 0 changed; owner-app cache A→B→A ok (TS7101 / TS7202 404) | `r1/proof.md` |
| KKT harness vs phase-oa1 | 384 responses, 0 differences, 0 added fields, 2 order-only lists (the same 2 in the OA1-vs-OA1 control) | `r1/golden.log`, `r1/golden_control.log` |
| FIN vs phase-oa1 | 396 responses, 0 differences, 0 added fields, 17 order-only (control: 40) | `r1/fin_golden.log`, `r1/fin_control.log` |
| Website speed, interleaved, 3 runs (p95 %) | 0 errors. No screen over +10 % in 2 of 3. Wizard grid −18.3 / +18.4 / +1.0 (noise, as in OA1 / OA2); booking detail −1.0 / −5.4 / +7.9; every other screen within ±5.8 % | `r1/speed1..3.log` |
| Live-like boot on kkt_r5_src | clean; only OA2's expected writes (ownerapp.phone.link permission, Super Admin gains it, empty owner_app_links + 5 indexes); no renumbering; Q-96 identical | `r1/boot.json` |

## Gate safety: no leak when a waiting phone goes away (r1 finish)
- **In process** (`r1/finish/gate_race2.txt`). `routers/owner_app.py::_gate` as is, with max = 1 (TURN-like) and max = 2 (COLD-like).
  - Callers were killed at random points mid-wait, at the 5 s timeout edge, with no delay, with a full line, and at the exact wake-up moment (2,000 reps each).
  - **PASS 10/10.** The semaphore is back to max, running = waiting = 0, no queued waiters, and the next call gets in after 0.01 ms.
- **Over HTTP** (`r1/finish/http_race.json`). A 1-worker lab server with a lab-only `/api/_lab/gates` probe. In each of 3 rounds, 40 phones fire cold reports at once and 4 of 5 hang up mid-wait.
  - During the wait, the TURN gate had waiting = 38.
  - 12 s later: semaphores turn 1/1 and cold 2/2, running = waiting = 0. A normal call got 200 in 36 / 43 / 37 ms.
  - **PASS 3/3.**
- **No fix was needed in `_gate`.**

## Known platform issue: keep-alive drop (deferred to pocket KA)
**What happens.** Under the overload, a phone sometimes gets no answer at all: the connection is closed without a response. The client sees status 0, "RemoteDisconnected".

**Per-run numbers.** The finish ran 6 overload runs, each on a fresh kkt_volume copy, with 20 phones × 60 cold calls a minute plus a staff website loop, for 60 s (`r1/finish/drops_summary.txt`):

| Run | Workers | Calls | 200 | 429 (all SLOW_DOWN + Retry-After) | Dropped | 5xx at the client | Website calls / non-2xx |
|---|---|---|---|---|---|---|---|
| w1 run 1 | 1 | 271 | 255 | 12 | **4** | 0 | 1,107 / 0 |
| w1 run 2 | 1 | 276 | 262 | 14 | 0 | 0 | 981 / 0 |
| w1 run 3 | 1 | 270 | 257 | 13 | 0 | 0 | 990 / 0 |
| w2 run 1 | 2 | 467 | 463 | 4 | 0 | 0 | 1,116 / 0 |
| w2 run 2 | 2 | 478 | 478 | 0 | 0 | 0 | 1,179 / 0 |
| w2 run 3 | 2 | 478 | 477 | 1 | 0 | 0 | 1,017 / 0 |

The earlier r1 gate run (`r1/r1_overload_vol.log`) also had 2 device threads die on "Remote end closed connection without response". The traced dev run (`/root/oa2r1/dev/`) had 1 drop.

**Server-log signature.** Each dropped call is exactly one server line, `RuntimeError: No response returned.`, raised from Starlette `BaseHTTPMiddleware.call_next` inside `ObservabilityMiddleware.dispatch` (infra.py). The request then logs as 500 at **~5,010 ms**: 5010.6, 5080.6, 5013.3 and 5042.8 ms in w1 run 1. No 500 ever reached a client.

**Cause: uvicorn 0.25.0 (pinned).** The bug was fixed upstream in uvicorn 0.27.1 by **PR encode/uvicorn#2243**. It goes like this:
1. Every response through a BaseHTTPMiddleware sends its body, then a separate final empty chunk.
2. A keep-alive client sends the next request as soon as it has the whole body (by Content-Length), before that final chunk.
3. uvicorn treats that request as "pipelined". When the previous response completes, it arms the 5 s keep-alive timer, and nothing disarms it for the queued request.
4. If that request runs ≥ 5 s, the timer closes the socket at 5 s and the request gets no response.

Owner-app calls under overload hit this because the TURN / COLD bounded wait is exactly 5 s. It is not a `_gate` bug: see the races above.

**Toy repro** (`r1/finish/ka_repro.txt`; `ka_app.py` is a plain Starlette app with one BaseHTTPMiddleware and no ERP code; `ka_repro.py` is a raw-socket keep-alive client):
- default uvicorn 0.25 (keep-alive 5 s): a 6 s second call is DROPPED at 5,051 ms, twice. A 4.9 s call gets 200.
- `--timeout-keep-alive 75`: 200.
- env `UVICORN_TIMEOUT_KEEP_ALIVE=75`: 200.
- uvicorn 0.27.1 with the default 5 s: 200.

**Scope.** Website requests over 5 s are exposed the same way; this is pre-existing in R7 (live). The owner app makes it visible because its bounded wait sits right at 5 s.

**Decision (orchestrator, 2026-12-06).**
- The r1 code stays as is: no `_gate` change.
- This is **closed by pocket KA before the Release-8 gate**. KA is its own branch `ka`, stacked on oa2. It moves uvicorn to the smallest fixed version (0.27.1) and proves 0 dropped calls: overload ×3 on 1 and 2 workers, the full suites in both modes, website speed, and a live-like boot.

**How the app is started (noted for KA, not changed):**
- **Preview:** supervisor (`/etc/supervisor/conf.d/supervisord.conf`, platform read-only) runs `/etc/supervisor/emergent-env-exec /root/.venv/bin/uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1 --reload`. emergent-env-exec sources the pushed secrets (`/dev/shm/emergent/app.env`) first, so a `UVICORN_*` env value would reach the uvicorn CLI.
- **Live billpe.com:** `/api/health` says `runtime: {workers: 1, reload: false}`. That is a platform start command without `--reload`, and the repo cannot see its exact flags. There is no Procfile or start script in the repo.
- **Pins:** `backend/requirements.txt` pins `uvicorn==0.25.0`, `httptools==0.9.0`, `uvloop==0.23.0`, `h11==0.16.0`, `starlette==0.37.2` and `fastapi==0.110.1`. Nothing else pins uvicorn; the lab and tool scripts call `python -m uvicorn` / `uvicorn` with no version.

## Suites (r1 finish, on oa2)
Same 15 files as the r1 gate plus `test_round3`:
- owner_app shards: test_oa0_docs, test_oa1_owner_app, test_oa2_owner_app_reports, test_oa2r1_cold_gate, test_permission_matrix, test_phase_4, test_mc2_company, test_audit_history, test_mc0_scope, test_bk2_numbers;
- static gates: test_no_hardcoded_credentials, test_format_gate, test_openapi_snapshot, test_index_snapshot, test_round3.

Setup: 1 xdist worker, a lab copy of kkt_oa2_src in a private mongod (`/root/gr2/suites.sh`).

| Mode | Result |
|---|---|
| standalone | 120 passed, 3 failed |
| replica set (KKT_TXN_STRICT=1) | 120 passed, 3 failed |

- **The 3 failures are the known fork-rewrite failures.** They are test text only, and TF fixes them next:
  1. `test_format_gate::test_backend_ruff_format_clean`: the 5 fork-re-wrapped test files test_kkt_erp, test_phase_11b, test_phase_1_5, test_phase_8b and test_phase_c_refocus.
  2. `test_round3::test_d4_copied_preview_url_on_the_prod_site_stays_dormant_red`: the pair was split by the host rewrite.
  3. `test_round3::test_d4_matching_host_switches_on_preview_and_prod`: the same split.
- The r1 gate before fork #3 had 95 passed and only the format gate failing; test_round3 was not in that list.
- `test_oa2r1_cold_gate`: 15 / 15 pass.
- OpenAPI on a scratch server of oa2: **200** (744,202 B).
- `python -m tools.owner_app_docs --check`: **"docs match the code"**.
- Evidence: `r1/finish/suite_*_result.txt`, `openapi.txt`, `docs_check.txt`.

## Open items after r1
1. **KA:** the uvicorn keep-alive drop (above). Q-255b "0 dropped" is deferred until then.
2. **TF:** the 3 known fork-rewrite test failures (`test_format_gate` ruff on 5 files; `test_round3` D4 ×2). They are test text only.
3. **Q-247 / Q-257 Plan:** the wizard-grid p95 is noisy (the Must is met).
4. **Connection-matrix flake:** as in OA2 (not in the r1 shards).
