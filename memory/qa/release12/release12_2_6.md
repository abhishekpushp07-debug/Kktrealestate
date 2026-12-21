# Release 12.2.6 — TIE (tie-out truth, FIN-2 tie winner, collapsed-rail mark, signed-out theme) + BADF1

Candidate `cand1226` = main `c14323a2` (12.2.5 + AP-UI7/7b mobile-only) + `tie1` + `tie2` + `lg2` + `tt1` + `badf1` +
version 12.2.6. Gate run alone on private copies (worktree + lab data on /var/lib/kkt_lab). `mobile/` untouched.
Pockets (phaseTIE/requirement.md): TIE1, TIE2, LG2, TT1 + **BADF1** (added by the orchestrator during the phase; the
requirement doc text is left as is).

## What ships
| commit | what |
|---|---|
| 456bba2e | TIE1 (JRN-1236, REQ-1855): the Activity tie-out applies the viewer's EL2 visibility (a non-Owner never reads el.* / ownerapp.panic) + a NEW exact tie (report + EL2-hidden rows == every audit row); tieout tools resolve their own tree (no hard-coded /app); `test_tie1_activity_el2` |
| a4955f00 | TIE2 (JRN-1237, REQ-1856): FIN-2 mode order = amount, then receipts, then the masters' display order (Cash, Cheque, NEFT/RTGS, UPI, DD, Loan); one engine for website + owner app; `test_tie2_fin2_tie` |
| 58bd75a7 | LG2 (JRN-1239, REQ-1857): `brand/kkt_mark.webp/.png` (208×70) cut from the ruby master's own pixels (letters only, no redraw); collapsed rail shows it at 52 px |
| 8735ffad | TT1 (JRN-1240/1241, REQ-1858): signed out, a theme switch stays on the device (no save, no toast); signed in unchanged; `theme.test.js` |
| 5527cacf | BADF1: owner-app CASH-DAY: one date alone is that day (a lone To before today answered BAD_FILTER); `test_badf1_cash_day_dates` |
| 6127f216 | version 12.2.6 + openapi |
| (this commit) | release docs + orchestrator docs (phaseAPUI7/, phaseTIE/, FORK_START_HERE, overview, mobile/commit_log) |

## Diagnoses
- **TIE1** (2/581 rows): deterministic, not live-log timing: report 29,105 vs raw 29,217 before and after the call;
  the 112 rows were exactly the EL actions hidden from the tie-out's viewer (admin@kkt.in, not the Owner) by the EL2 law.
  App correct (admin: plain probe 1 / el.* probe 0; Owner: el.* 1) → no app change; law fix with written reason, nothing loosened.
- **TIE2**: `sorted(key=-amount)` kept Mongo's arrival order on equal amounts (unsorted `$or`, plan-dependent).
- **BADF1**: `_day_book` set each missing date to *today* on its own; the app's FilterBar sets From / To separately, so a
  lone To before today = today → To (descending) → the website's 422 → BAD_FILTER. Not a stale filter / missing id /
  scope bug (CASH-DAY has no filters). Production could hit it.

## Gate (cand1226 = 6127f216)
| check | result |
|---|---|
| backend suite, standalone (sa) | **2,133 passed**, 14 skipped, 0 failed (4 shards: 648 / 449 / 500 / 536; same 14 skips as 12.2.5) |
| backend suite, replica set (rs) | **2,135 passed**, 12 skipped, 0 failed (648 / 451 / 500 / 536) |
| new backend tests | test_tie1_activity_el2 (1), test_tie2_fin2_tie (2), test_badf1_cash_day_dates (4): in sa + rs above; before-fix: TIE2 2 failed, BADF1 2 failed |
| website | jest **11/11** (incl. theme.test.js 3; before-fix 1 failed); `yarn build` OK |
| FIN golden + Universal twins (12.2.5 vs 12.2.6, one fresh preview copy) | 396 responses, **0 differences**, 0 added fields; Universal 23 presets (+ as-of) **0 differences**. Declared TIE2 diff: the golden data has no equal-amount mode tie, so 0 sentence changes. 17 order-only lists (FIN-2 drill rows + xlsx Data, tied sort keys); the same kind occurs 12.2.5 → 12.2.5 (10 lists, b25 vs b25r), i.e. not from TIE2 |
| tieout on a fresh preview copy (12.2.6 tools + server) | **581/581 PASS, 0 FAIL** (Q-1731) |
| TIE2 tie fixture (copy: day A P5 1 × ₹50,000 vs NEFT 1 × ₹50,000; day B NEFT 2 × ₹25,000 vs UPI 1 × ₹50,000), engine 20 runs per day, index on/off (plan forced) + arrival order flipped | 12.2.5 code: **2 distinct winners on each day**; 12.2.6: **1** — A "P5 mode brought the most: 50 %" (display order), B "NEFT / RTGS brought the most: 50 %" (more receipts) (Q-1732 0) |
| TIE2 API (12.2.6 server on the fixture copy) | website POST /api/powerful/fin/FIN-2 and owner app GET fin-2 name the same winner as the engine on both days (200/200) |
| BADF1 API (owner app GET cash-day, level company) | no dates 200 (today); lone To yesterday **200** (that day); lone From 120 d ago **200** (that day); real 120-day range **422 BAD_FILTER** "Range must be ascending and at most 92 days" |
| LG2 browser (lab build, 1280 + 1440, Day + Night) | collapsed rail: `kkt_mark.webp` 52 × 18 px inside the 72 px rail, theme as set; expanded: the 46 px wordmark (day / night file) unchanged |
| TT1 browser | /login: switch night → day, 0 "Theme not saved" toasts, 0 preference calls, reload keeps day; signed in: switch → 1 PATCH, profile ui_theme night → day, 0 toasts |
| boot 12.2.5 → 12.2.6 → 12.2.6 again → 12.2.5 (one copy) | every boot ok, transactions on, 12/12 pages; FIN 0 differences each way (10 order-only lists, the same in 12.2.5 → 12.2.5). 12.2.6-again: startup "follower" (the build's start-up already done: steps skipped by design) |
| owner-app docs | `owner_app_docs --check`: docs match the code |

## Carried residuals (unchanged from 12.2.5; recheck each release)
- No dependency change in 12.2.6 (requirements.txt, package.json, yarn.lock identical to 12.2.5).
- CVE-2025-62727 guarded (B3b Range guard); Starlette 0.48 1.x-only advisories (B3 caps); orjson (no fix); litellm 1.80.0
  (Emergent wheel); pip / setuptools (tooling); svgo / css-what / glob (build-time); LOGO1 night WebP Plan miss.
- FLK-S1 (`test_statement_needs_customer`): diagnostic plugin on in sa + rs: passed in sa (06:33) and rs (07:12); no recurrence.

## Backlog from this phase
- **LOGN1**: "Future exception was never retrieved" in backend.err.log when a cached engine build raises (noise only).
- FIN-2 drill rows / xlsx Data: rows with tied sort keys come in plan order (order-only, not figures).

## Merge
- main fast-forwarded to cand1226 (6127f216); release docs + orchestrator docs commit **c06b7611** (pathspec, memory only);
  tags `phase-tie`, `phase-badf1`, `phase-release-12.2.6` → c06b7611.
- Preview (backend + frontend restarted): /api/health 12.2.6, build c06b7611, startup done; /login 200; brand/kkt_mark.webp
  200; Range guard: /api multi-range 416. TT1 on preview /login: switch → 0 toasts, reload keeps the theme.
- `merge_check.sh` exit 0 (FRONTEND == HEAD, 428 GET routes 100 % covered, 0 leaks, 0 5xx, Expo 200).
- OB2 off-box: upload stamp 20261221T080112Z (305,378,416 bytes) exit 0; restore-check exit 0, 0 refs changed since upload.
- test_credentials.md unchanged and current (no account change in 12.2.6).
- Live: unchanged until the owner Publishes (owner_deploy_12_2_6.md).
