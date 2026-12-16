# Release 9: gate report

- **main = bf99b37 = tag phase-release-9** (tag object 6d9f81d). This is R8 plus 9 pocket merges (app code tested at r9
  `fc8696e`), plus one docs-only merge of main's memory/ commits since R8 (`bf99b37`). `git diff fc8696e..bf99b37` touches
  memory/ only (131 files, 0 outside memory/).
- Spec: `memory/product/phaseR9/requirement.md` + `journeys.md` (REQ-1364…1370, Q-313…314, JRN-801…806).
- Evidence: `memory/qa/release9/evidence/`. Run log: `/root/r9/gate/steps.txt`, `/root/r9/steps.md`.

## Merges (row 1): 9, all `--no-ff`, 0 conflicts
| # | Tag | Commit | What |
|---|---|---|---|
| 1 | phase-bk3 | 8ef26d5 | gap-free customer / lead / refund / waiver / service-request numbers |
| 2 | phase-f2m | f892c28 | FIN-2 "cheques in hand" = every cheque not cleared/bounced by the period end |
| 3 | phase-a2x | 2c7c054 | CUS-1 drill vs statement test reads every page (tests) |
| 4 | phase-ob | 84351fc | off-box dev backup tool (tools) |
| 5 | phase-oa3a | 2a510e9 | owner-app reports group 2 (SAL-1, UNI-BOOK, CASH-DAY, HISTORY, CUS-1) |
| 6 | phase-p5t | e9498f1 | P5 scans exact (tests) |
| 7 | phase-ub5 | fa79357 | Universal book needs the P5 right (website) |
| 8 | phase-gs | 5cfb5d4 | golden.sh serve/stop fix (tools) |
| 9 | phase-ob-r1 | d589589 | OB test restores MONGO_URL/DB_NAME (tests); found by this gate (sa shard 1) |

## Rows (each from the step's own result file)
| Row | Result | Evidence |
|---|---|---|
| 2 suites | sa 4×1: 338+493+356+503 = **1,690 passed, 0 failed**. rs 4×1: 338+493+358+503 = **1,692 / 0**. Shuffled seed 9 (4 consecutive chunks of the one seed-9 order, each ≤ 13 min): 388+339+409+554 = **1,690 / 0** | suite_results.txt |
| 3 static + format | 49 passed, 0 failed | suite_results.txt |
| 4 harness / FIN vs R8 | harness 384 compared, **0 differences**, 0 added, base2 (same-code control) recorded, noise 0. FIN 396 compared, 26 differences, **all of them the FIN-2 definition text** (expected F2M), 0 figure diffs | golden.log, fin.log |
| 5 connection matrix ×3 | 1 passed ×3 | suite_results.txt |
| 6 isolation | preview copy (kkt_oa2_src; KKT / TS7101 / TS7202 + staff): PASS, 386 GET routes, 100% coverage, 5xx 0. Volume copy: PASS | iso_preview.log, iso_vol.log |
| 7 P5 scan as non-P5 | owner app (oa3a_lab): all checks ok (UNI-BOOK 403 + not in the catalog for Account-only). Website: A4 Q-156 0, A5 Q-159 0, A6 Q-162 0 leaks; plus the P5T/UB5 tests in the suites | p5_app.json, p5_web_*.log |
| 8 speed ×3 + control | wizard p95 −1.6 / +0.9 / −21.5 %, **R8-vs-R8 control +0.7 %** (wizard re-checked explicitly: no regression). Hub p95 +8.7 / −6.7 / −1.7 %. Sign-in ≤ ±0.7 %. Errors 0. Q-252 (20 phones × 10 reports, volume copy): website p95 **+9.4 %** (≤ 15); 429 lane 637 of 3,180 phone calls (OA3a 636) | speed*.json, q252.json |
| 9 burst / flood / unlink (1 worker) | 3/3 PASS | rr_steps.txt |
| 10 boot as live + no-env | see below: accepted as passing. No-env: 0 OWNER_APP_*/SITEPE_* vars; /api/health, /api/owner-app/v1/health, /api/openapi.json all 200; the 1 Traceback is the known bcrypt-version warning | boot.json, oahealth.txt |
| 11 owner_app_docs --check | green | docs_check.txt |
| 12 non-home (TS7303/7404/7505 seeded on a live-like copy) | literals 0 forbidden (311 files); API 0 (324 routes ×2); screens 0 (49 ×2, errors 0); SitePe + owner-app routes 404 (PASS ×5); MC4 tie-outs 0 disagree (5 companies) | literals.log, *_invisible_*.json, mc4_tieouts.log |
| 13 fresh frontend | after the FF + restart: `HEAD bf99b37 · served static/js/main.67262f1c.js · fresh static/js/main.67262f1c.js · SERVED == FRESH`. The external preview URL serves the same `main.67262f1c.js`, and `/api/health` build = bf99b37 (R8 was main.31717cfe) | below |
| 14 backups | bundle + forkpack + off-box upload / restore-check after the tag | below |
| env (REQ-1367) | required env vars R8 11 = r9 11, no new one; requirements.txt / package.json unchanged | env_req_*.txt |

### Row 10: boot is accepted as passing. Both differences are expected by design.
- The bk2_boot tool printed PASS=false. 14 of its 15 conditions are true: stamp done and equal, 0 company-less docs,
  sweep ok, 0 non-200, signup off and unreachable, 1 company, q96 identical, 0 unintended writes, site-reports
  not_connected, booking / demand / CN / visit numbers identical before = after.
- The false one is `kkt_diff_vs_release5` = 1 path, `/api/powerful/fin/FIN-2` `definitions[1].text`. **Expected by design:**
  F2M, commit `f892c28` ("FIN-2 cheques in hand = definitions.cheques_in_hand(period end)").
- Also reported (not part of PASS): `permissions_changed` route_refs on `reports.cash_vs_account.view` / `.export` +11
  universal routes. **Expected by design:** UB5, commits `a86ead6` / `fa79357` (the universal guard now also needs the P5 right).
- Root accepted row 10 as passing.

## Q-314: reruns not caused by a pod restart or a real fix = 2 (Must ≤ 2)
1. static: the format gate needs frontend/node_modules in the worktree. This was setup: linked /app/frontend/node_modules.
2. p5_web: a5/a6 need a server URL + DEMO_PASSWORD (my invocation).

Not counted: sa shard 1 was rerun after the real fix OB-r1, and one pod restart (~20:52 UTC) killed rs shard 3. One owner
pause (GitHub save) happened at 21:31 to 21:53.

## Defect found by the gate
- `tests/test_offbox_backup.py` called `ob.main()`, which sets MONGO_URL/DB_NAME to a dead DB for the process. The test did
  not restore them, which poisoned every later test in the same pytest worker (19 failed + 4 errors in sa shard 1).
- Fixed as phase-ob-r1 (tests only, +3). The rs shard 1 with that test at position 23/63 then passed (338/0).
- Rule change (root): any pocket that adds or changes a test file runs ONE full sa.

## Facts for the independent preview pass
- Test credentials: `/app/memory/test_credentials.md`.
- Release 9 changes to check:
  - FIN-2 "cheques in hand" text and figures;
  - BK3 numbering in TS7101;
  - UB5: Universal book hidden / 403 for a non-P5 custom role;
  - owner-app catalog: UNI-BOOK / CASH-DAY need P5 (API only).
