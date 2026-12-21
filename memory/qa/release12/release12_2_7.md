# Release 12.2.7: ORD (stable row order) + LOGN1 (quiet error log)

Candidate `cand1227` = main `6dcc0054` (12.2.6 + AP-Q6 mobile-only) + `ord1` + `logn1` + version 12.2.7. The gate ran alone on private
copies: worktree and lab data on /var/lib/kkt_lab, /app disk ≥ 1.5 GB free, 6.0 GB memory guard (stop before).
`mobile/` was not touched.

## What ships
| commit | what |
|---|---|
| 5827368f (ord1 r2; after 63448ffb / c5adf714) | ORD1 (REQ-1860/1861): `B.uid(row)` is the final tie-breaker after the existing sort keys: Powerful drill (website + owner app), Universal drill, FIN-2 receipts / in-hand / bounced lists and FIN-2 detail rows (drills, xlsx Data). `test_ord1_stable_order` |
| 3d340b1c (logn1) | LOGN1 (REQ-1862): a refused cached build marks its future's exception retrieved. Coalesced waiters still get the error, the API answer is unchanged, and nothing is logged as "never retrieved". `test_logn1_quiet_future` |
| 112a5513 | version 12.2.7 + openapi |
| (this commit) | release docs + phaseORD/ + tester files (e1_tests, e1_test_reports 95–97) |

## ORD1: how it was decided
- First try (63448ffb, then c5adf714): make every report-engine find read in a fixed order (`_id`, then `$natural`).
  The 12.2.7-vs-12.2.7 twin was perfect (0 / 0), but against 12.2.6 the order of the *inputs* moved:
  - FIN-1 "top due" top-10 cut on equal-due ties: 8 lists;
  - FIN-3 per-bill `open` and debtors' `oldest_bill` among equal-due bills (receipts allocate in read order).
  Totals were equal, but there were 127,812 row-value differences, which broke the "no figure / row-set change" rule.
- Shipped (5827368f): tie-breakers on the **output** lists only, so every computation reads exactly as in 12.2.6.
- Backlog **ORD2**: FIN-3's allocation across bills with the same due date still follows the database's read order.
  It is the same in every run seen so far, but no rule fixes it. It needs its own rule (for example the bill number,
  matching the ledger's FIFO) and its own FIN golden review.

## Gate (cand1227 = 112a5513)
| check | result |
|---|---|
| backend suite, standalone (sa) | **2,137 passed**, 14 skipped, 0 failed (594 / 473 / 569 / 501) |
| backend suite, replica set (rs) | **2,138 passed**, 12 skipped, 0 failed (594 / 473 / 569 / 502). `test_ci_build` (a full CI=true yarn build, about 1.1 GB of node) was deselected here and run alone afterwards: 1 passed. Run together with the suite, it pushed the box to the 6.0 GB guard |
| new tests | test_ord1_stable_order (3; on 12.2.6 code: no tie-breaker, 3 errors), test_logn1_quiet_future (1; on 12.2.6 code: 1 failed, "Future exception was never retrieved"). Both are in sa + rs |
| website | jest 11/11, `yarn build` OK (no frontend change) |
| FIN golden + Universal, 12.2.6 vs 12.2.7 (one fresh preview copy) | 396 responses, **0 differences**, 0 added fields. **174 order-only lists**, all "same rows, tied sort keys": drill rows of FIN-1 / FIN-2 / FIN-3 / FIN-5 (22 / 18 / 22 / 22 per viewer set) and the FIN-2 lists / xlsx Data. Universal 23 presets (+ as-of): 0 differences |
| **Q-1733** twin 12.2.7 vs 12.2.7 (two fresh restores + boots) | FIN **0 differences, 0 order-only lists** (Must 0); Universal 0 |
| tieout on a fresh preview copy (12.2.7) | **581/581 PASS, 0 FAIL** |
| **Q-1734** LOGN1 meter: 20 refused owner-app CASH-DAY calls (120-day range, 422 BAD_FILTER) | 12.2.6: 20 "never retrieved" lines; **12.2.7: 0** (Must 0); answers unchanged (20 × 422 BAD_FILTER both) |
| BADF1 regression (owner-app cash-day) | no dates 200 · lone To yesterday 200 · lone From 120 d ago 200 · real 120-day range 422 BAD_FILTER (as 12.2.6) |
| boot 12.2.6 → 12.2.7 → 12.2.7 again → 12.2.6 (one copy) | every boot ok, transactions on, 12/12 pages. FIN 0 differences each way. Order-only lists: 12.2.6 → 12.2.7: 196 (ties now fixed); **12.2.7 → 12.2.7 again: 0**; 12.2.6 → 12.2.6 again: **35**, i.e. 12.2.6 itself was not stable. The 12.2.7-again boot ran as startup "follower" (start-up already done for the build, by design) |
| tester files | `e1_tests/test_tscheck_dep_release_1225.py` + `test_tscheck_apui7_figures_parity.py` need the live preview server (localhost:8001 / 3000), so they are kept out of sa / rs. One run on preview (12.2.6): 19 passed, 1 failed. The failure is `test_health_version`, which pins "12.2.5" (stale tester assertion, not a product failure) |

## Gate incidents
- The 6.0 GB guard (stop before; unreclaimable = memory.current minus file cache, at ≥ 5.9 GB) stopped the gate twice,
  at 09:28 and 09:50, both times during sa shard 4 when `test_ci_build`'s yarn build ran next to the lab mongod and test
  server (with the Expo dev server, about 0.7 GB, running). Shard 4 pytest had already completed (501 passed, 5 skipped)
  both times. Fix: lab mongod cache 0.25 GB, shard start waits for < 4.7 GB, `test_ci_build` alone.
- The pod restarted about 10:05 and /var/lib/kkt_lab was wiped. Commits are in /app/.git and the evidence in /root/c127,
  so nothing was lost; the worktree was recreated from `cand1227` and rs re-run from the start.

## Carried residuals (unchanged; recheck each release)
- No dependency change (requirements.txt, package.json, yarn.lock identical to 12.2.6).
- CVE-2025-62727 Range guard (B3b); Starlette 1.x-only advisories (B3 caps); orjson; litellm 1.80.0; pip / setuptools;
  svgo / css-what / glob; LOGO1 night WebP Plan miss.
- FLK-S1 diagnostic plugin on in sa + rs: passed in sa (09:14) and rs (10:33); no recurrence.

## Merge
- main fast-forwarded to cand1227 (112a5513). The release docs, phaseORD and tester files commit is **3a97b068**
  (pathspec). Tags `phase-ord`, `phase-logn1`, `phase-release-12.2.7` → 3a97b068.
- Preview, after a backend + frontend restart: /api/health 12.2.7, build 3a97b068, startup done; /login 200; /api
  multi-range 416. backend.err.log has 0 "never retrieved" lines since the 12.2.7 start; the 6 earlier lines are from
  12.2.6.
- `merge_check.sh` exit 0: FRONTEND == HEAD, 428 GET routes at 100 % coverage, 0 leaks, 0 5xx.
- OB2 off-box upload: stamp 20261221T110021Z (306,028,136 bytes), exit 0. restore-check exit 0, 0 refs changed.
- test_credentials.md is unchanged and current.
- Left untracked for the orchestrator: backend/e1_tests/test_tscheck_badf1_cash_day_dates.py (not on the list), and
  the working-tree edit to memory/mobile/commit_log.md.
- Live does not change until the owner Publishes (owner_deploy_12_2_7.md).
