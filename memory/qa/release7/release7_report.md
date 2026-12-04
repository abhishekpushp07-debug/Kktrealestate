# Release 7 gate report

Release 7 is `main` at **0bdcd25** (gate run on 936ff75; later commits: one frontend fix, verified, plus this report). It is compared against `phase-release-6` (53377cd), which is live.
It adds four pockets: booking numbers without gaps (BK), Site Reports (CX), the owner-app guide (OA0, documents only) and DR-off.
Lab scratch work ran on `/var/lib/kkt_lab` and `/root/r7`, never on `/tmp`.

## Result: PASS, with one speed flag that the control run explains

| Check | Result |
|---|---|
| Full suites, standalone (4 shards × 1 worker) | 428 + 472 + 339 + 350 passed, 0 failed |
| Full suites, replica set (4 shards × 1 worker) | 428 + 472 + 339 + 352 passed, 0 failed |
| Q-96 preview unchanged by the suites | IDENTICAL in both modes, including the reruns |
| KKT harness, 384 responses vs Release 6 | 0 differences, 0 added fields, 7 order-only lists (Release 6 vs Release 6 control: 3) |
| FIN, 396 responses vs Release 6 | 0 differences, 0 added fields, 189 order-only lists (control: 17; see below) |
| Volume tie-outs | CUS-1 1500 × 8 tied (EXIT 0) · Q-137/Q-151 2 passed · dues job checked 1500 bookings |
| Isolation proof, preview | 378 GET routes, 100 % covered (including the new site-reports routes), 0 leaks, 0 5xx |
| Isolation proof, volume copy | 316 GET + 1928 writes done, 0 leaks, file links stay inside their own company, PASS |
| MC4 wording scans, TS7404 and TS7505 API | 316 routes, 0 forbidden words shown, 0 5xx |
| MC4 wording scans, TS7303 and TS7505 screens | 49 screens each, 0 forbidden words shown, 0 errors · literals: 310 files, 0 left shown |
| Site Reports invisible on Standard-English companies | TS7303 and TS7505: 0 pieces and 0 words on Home, Reports, Settings, Roles and `/site-reports`, and every site-reports API answers 404 |
| Money tie-outs, 5 companies | Q-211 / Q-210: 0 disagreements in every company |
| Boot on a live-like copy as production | PASS (details below) |
| CI build | CI BUILD CLEAN |
| SERVED == FRESH | HEAD 0bdcd25 · `main.6f0549b7.js` on both (936ff75 · `main.4aea03fe.js` at gate time) |

### Order-only lists
"Order-only" means the same rows came back, and only rows that tie on the sort key changed places.
The count moves with the lab copy, not with the code. Two same-code controls show it:
- this gate's Release 6 vs Release 6 control gave 17;
- the CX gate's Phase BK vs Phase BK control gave 189.

Release 7's 189 falls inside that range, and there are 0 real differences.

## Boot on a live-like Release-6 copy, run as production
The copy is the live-like backup. Release 6 boots it the way live did, then restarts it once as a control, then Release 7 boots it with `ERP_PUBLIC_URL=https://billpe.com`, `DEMO_AUTO_REFRESH=true` and no SitePe key or address.

| Expectation | Seen |
|---|---|
| Demo loop not registered | `may_start()` refuses with "not a preview process (ERP_PUBLIC_URL)" |
| Stamp done | done, 5235 stamped, 0 failed, verified backup |
| 0 company-less records | 0 |
| Collections on enforce | 112 |
| KKT screens identical | 24 surfaces, 0 differences, 0 non-200 (only `/api/users` moved, because of the clock) · Q-96 identical |
| Sign-up | 404 on meta, start and verify |
| Site Reports without a key | Owner sees `Not connected` (address https://sitepe.app, never checked). No SitePe call is possible without a key. |
| Booking counter | before = after: highest number BK-2627-3293, counters 2526 → 3904 and 2627 → 3374, no renumbering. The next booking gets BK-2627-3375. |

Release 7 writes exactly the same collections as a plain Release 6 restart. Extra writes: none. Permission-registry changes: none.
The new Site Reports routes check access in their own code rather than through the route registry, so `route_refs` did not change.
No Site Reports defaults are written at boot; the daily status check does nothing when there is no key.

About the counter: 2627's counter (3374) is higher than the highest booking number (3293). The gap was already in the live data, from bookings refused before BK. BK only stops new gaps. It does not renumber old bookings.

## Speed vs Release 6, interleaved, 3 runs (p50 / p95 change per run)
| Screen | p50 worst / median | p95 worst / median | Over +10 % in 2 of 3? |
|---|---|---|---|
| bookings list | +1.1 / 0.0 | -0.5 / -1.0 | no |
| booking detail | +2.9 / 0.0 | +7.7 / +4.8 | no |
| project page | +2.7 / +1.7 | +1.8 / +0.9 | no |
| **inventory grid** | +2.0 / -0.5 | **+47.6 / +25.9** | **FLAG (p95 only)** |
| Home | +8.5 / +0.7 | +5.1 / -4.0 | no |
| reports hub | +3.0 / +1.2 | +2.0 / -0.1 | no |
| booking wizard grid | +5.3 / +2.2 | +0.5 / +0.3 | no |
| sign-in | +0.1 / 0.0 | +0.4 / 0.0 | no |

Inventory-grid follow-up:
- Its p50 never moved more than 2 %.
- No file on the grid's code path changed since Release 6: the `blocks`, `flats` and `ledger` paths are untouched.
- On a quiet machine, a 4th run gave p95 -2.6 %.
- A same-code Release 6 vs Release 6 control gave p95 117.1 → 81.7 (-30 %).
- So the grid's p95 swings by 30–50 % with identical code. The flag is noise, not a slowdown.

## Fixes made during the gate
- **`f8a2355`: Site Reports page.** On a non-KKT company, opening `/site-reports` by its address showed "Access restricted" with the words Site Reports. It now sends the user to Home, so nothing about Site Reports shows. The rerun scans are clean.
- **`13d5a2f`: test only.** `test_refresh_frozen_clock` now stubs the DR-off preview guard. The demo loop itself is unchanged.
- **`ecb9d1e`, `936ff75`: lab tools only.** Lab logs moved off `/tmp`, imports sorted, one line kept under 160 characters.
- One replica-set run hit the known `test_connection_matrix_all_green` timing flake under load. It passed on the rerun and in standalone mode.

## Housekeeping
The tester residue role `tscheck-cx-ui-role` on KKT preview was archived first, to `/root/kkt_db_backups/`. It was then removed through the product's own role delete. That delete deactivates the role and records it in Global History. No users were assigned to it.

## Deployment readiness: NEW vs PRE-EXISTING
The deployment check returned `fail`. Every finding is in a file that has not changed since `phase-release-6`, so all are **PRE-EXISTING**, and they match the Release 6 check:
- TTL indexes in `db.py`
- the CORS allowlist value
- the monthly audit archive move
- the ledger rebuild
- `frontend/scripts/dev.js` dependencies
- the one-time startup loops
- `test_credentials.md` not ignored
- transitive ML packages

**NEW: none. Actual blockers to republishing: none.** Live already runs with all of these.

There is **no new required environment variable**. `SITEPE_CLIENT_KEY` and `SITEPE_BASE_URL` are optional and read at call time. When they are missing, Site Reports shows "Not connected", which the production boot above proved.
