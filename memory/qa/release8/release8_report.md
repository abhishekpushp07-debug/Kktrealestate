# Release 8 gate — report

Release 8 contains BK2, OA1, OA2 + r1…r5 (r3 = error registry, r4 = own lane, r5 = fair lane), KA, CM, TO, TO2, HA, HA-r1, SR0 (AGENTS.md / CLAUDE.md) and **R8 D1** (fixed during the gate).
- **Baseline:** phase-release-7 (cd3112c). Every diff-type check also has an R7-vs-R7 control.
- **Code:** frozen main f434edc, plus the gate fix r8f1, gives **78e2b4c**. Only docs come after it. The tag `phase-release-8` is on the docs commit.
- **Gate run:** 2026-12-09, 00:10–08:50 UTC.

## Result: PASS, with one fix during the gate (D1) and two speed flags that the controls explain

| # | Check (phaseR8 REQ-1300…1306, JRN-761…767) | Result |
|---|---|---|
| 1 | Boot as live (R7 → R8 on the kkt_r5_src copy, production env, with no OWNER_APP_* / SITEPE_*) | **PASS.** Boot 6.3 s. The only one-time writes are OA1's: permission `ownerapp.phone.link` (383 → 384), Super Admin gains it, and an empty `owner_app_links` collection with 4 indexes. Plain restart control writes: sessions, locks, speed sample, checks (as R7). Counters continue (BK-2627-3293, DM-2627-25466, CN-2627-0070, SV-2627-1988), nothing renumbered. Stamp done, 5235 rows, backup verified. Sweep ok, 0 found. Sign-up 404/404/404. Demo loop not registered ("not a preview process"). Site Reports **Not connected**. No History writes per boot. The daily reconcile was not due on this copy (no ledger writes). |
| 1b | Boot with no OWNER_APP_* / SITEPE_* (volume copy, 1 worker) | **PASS.** 0 such env vars set; `/api/health` 200, `/api/owner-app/v1/health` 200, openapi 200. The only log "error" is the known trapped passlib/bcrypt version warning. |
| 2 | Isolation proof, preview (KKT / TS7101 / TS7202) on 78e2b4c | **PASS.** 386 GET routes, 100 % coverage, 0 leaks, 816 search calls. 1960/1960 id-write attacks: 0 × 2xx, digests unchanged. Report caches A→B→A 0/0. 15 jobs, 0 errors. 22,991 ownership references, 0 cross-company. Numbering gapless. 0 5xx. |
| 3 | Isolation proof, volume copy (KKT / TS7531 / TS7642) | **PASS.** Same figures, 0 leaks, 0 5xx. |
| 4 | Volume tie-outs | **PASS.** CUS-1: 1500 customers × 8 checks, 0 differences. Q-137 / Q-151: 2 passed. Dues: 1500 bookings checked, job OK, 0 failed items. |
| 5 | MC4 wording + money scans and owner-app invisibility (seeded TS7303 / TS7404 / TS7505) | **PASS after D1.** First run: API TS7404 / TS7505 showed **3 forbidden** each ("Owner app (हिंदू)" in `/api/permissions`, `/admin/access/tree`, `/admin/access/registry`) → **D1**. On 78e2b4c: API forbidden 0 / 0. Screens 49 + 49 × 3 widths, 0 forbidden. Literals 0 left. Money tie-outs 0 disagreements. Site Reports invisible on 2/2. **Owner app invisible on 3/3:** 0 pieces, 0 words on dashboard / reports / settings / roles. `/owner-app/v1/link`, `/v1/me`, `/v1/catalog`, `/admin/links` and `/admin/report-health` answer **404**. |
| 6 | Harness (384 responses) vs R7 | **PASS.** 217 differences, all in one place: `/api/bootstrap.permissions` grew 383 → 384 rows. OA1's `ownerapp.phone.link` is inserted at sorted index 167, so the 217 later rows shift. 0 added fields, 13 order-only. Control R7 vs R7: 0 differences, 8 order-only. History-around answers are not part of the harness set. HA / HA-r1 were proved byte-identical where no sign-ins fall in the window (ha_report). |
| 7 | FIN golden (396 responses) vs R7 | **PASS.** 0 differences, 0 added fields, 10 order-only. Control: 0 differences. |
| 8 | Interleaved speed vs R7, 3 runs + a 4th quiet run + 3 R7-vs-R7 controls + 2 swapped runs | **PASS, 2 flags explained** (table below). Q-252 ×3: **+10.2 / +12.0 / +11.0 %** (limit 15). Q-284: flush p95 **−8.7 % (sa) / −6.3 % (rs)**; booking → Home p95 **−2.0 % / −14.1 %**; 0 missed. Flush bench (KKT ctx, 4 × 50): R7 145.5 / 161.9 ms vs main 144.0 / 160.8 ms (p50 / p95). |
| 9 | Full suites on the preview mongod (4 × 1, sa + rs) | **PASS.** Frozen main: sa **1661 / 0**, rs **1663 / 0**. Q-96 **IDENTICAL** after both, with test_r1_screens' preview session rows included. D1 tree: sa **1662 / 0**, rs **1664 / 0** (lab). |
| 10 | One shuffled full suite (seed 8, final main) | **PASS.** 1661 passed, 15 skipped, 0 failed. |
| 11 | Connection matrix alone × 3 (final main) | **PASS.** 3/3 green. |
| 12 | Overload set (final main, 1 worker) | **PASS.** KA 20 phones × 60/min: 0 dropped (0 reconnects), 0 5xx. Phone calls 200: 2544, 429: 636 / 636 / 635: that is 20 %, the r4 lane of 16 at 1 worker, documented and accepted in oa2r4_report. r4 burst: owner calls 200 / 429 only, website 854 / 854 × 200, p95 +0.9 %. r5 fake flood: real phone 200 share 1.0, 0 5xx, website 251 / 251 × 200. Website p95 under ~1,400 fake calls/s was 1.8 s, the same as the accepted r5 (1.6–1.7 s). |
| 13 | CI build + SERVED == FRESH | **PASS.** CI BUILD CLEAN. Served main.31717cfe.js == fresh (78e2b4c). |
| 14 | No new required env var | **PASS.** The required `os.environ[...]` set (backend, excl. tests / tools) is identical R7 vs main (11). OWNER_APP_* and SITEPE_* are optional. requirements.txt R7 → main: uvicorn 0.25.0 → 0.27.1 only. package.json unchanged. |
| 15 | Deployment readiness + clean install | **PASS (0 NEW blockers).** Every finding is in a file / line unchanged since phase-release-7 (list below). `py_compile` of all backend files OK. **pip on a clean venv:** `pip install -r requirements.txt` stops with ResolutionImpossible (emergentintegrations 0.2.2 vs the litellm URL pin). This is **identical on phase-release-7** (`--dry-run` EXIT 1 on both) and already noted in ka_report. The running venv's `pip check`: no broken requirements. |

## Fixes during the gate
- **D1: Owner-app words shown to Standard-English companies.**
  - **Found by:** check 5 (MC4 API scan). Introduced by OA1: the permission catalogue listed module "Owner app (हिंदू)" for every company.
  - **Pocket r8f1** (branch from f434edc):
    - The test went first: `tests/test_r8f1_owner_app_lists.py` failed on main and passed on r8f1.
    - The fix is `owner_app.hidden_codes(user)` (1 helper, 3 call sites): `/api/permissions`, `/api/admin/access/tree` and `/api/admin/access/registry` leave the owner-app codes out for a non-home company. rbac already never granted them there. The home company's answers are unchanged.
    - Size: +16 / −7 (roles.py +4/−5, access.py +4/−2, owner_app.py +8); branches +1 (one conditional expression).
  - **Gates:** full sa 1662 / 0, rs 1664 / 0, static 56 passed.
  - **MG merge 78e2b4c:** `pre-merge-r8f1` = f434edc, tag `phase-r8f1-merged`. Boot ok, openapi 200, DB diff `speed_samples` +1 only, SERVED == FRESH, own 54 / 54 sa + rs, isolation PASS.
  - **Rows re-run on 78e2b4c:** 2, 5, 6, 7, 13, plus all the lab rows (10, 11, 12, Q-252, Q-284, 1b). Rows 1, 3, 4 and 9 are untouched by the change, which affects these 3 GET lists for non-home companies only. Row 9's code differs from r8f1's tree only by the merge commit, and the D1 tree ran the full suites.

## Speed (p50 / p95 change, main vs R7 unless marked)
| screen | run 1 | run 2 | run 3 | run 4 (quiet) | R7 vs R7 ctl 1 | ctl 2 | ctl 3 |
|---|---|---|---|---|---|---|---|
| bookings list | +0.0 / +1.6 | −0.3 / +0.5 | −0.9 / −0.8 | +0.6 / −0.0 | +0.7 / +0.3 | | |
| booking detail | +0.0 / −2.7 | −0.3 / +2.3 | −1.5 / −1.6 | +0.0 / −5.6 | +1.3 / +1.5 | | |
| project page | +1.4 / +0.2 | +0.9 / −0.6 | +1.0 / −1.3 | +1.2 / −2.8 | +1.5 / +4.7 | | |
| inventory grid | −0.1 / **+12.9** | +1.3 / **+27.9** | −1.1 / **+15.9** | +2.0 / +4.4 | −1.0 / +2.1 | +2.4 / −8.9 | +0.7 / −1.7 |
| Home | −0.4 / +1.6 | −0.8 / +3.5 | −4.3 / +1.3 | +4.6 / −11.8 | −1.9 / +5.3 | | |
| reports hub | −0.1 / +1.7 | −0.5 / −31.1 | −1.6 / −3.0 | −0.1 / +25.3 | +1.4 / +2.4 | −0.7 / +0.5 | +0.4 / +3.9 |
| booking wizard grid | +35.0 / **+85.2** | +33.6 / +0.5 | +243.0 / **+48.8** | +36.9 / +1.3 | +2.2 / +0.3 | **+13.3 / +23.2** | **−68.3 / −16.6** |
| sign-in | −0.2 / +0.2 | −0.2 / +0.3 | −9.3 / −0.1 | +0.0 / +0.2 | −0.1 / −0.1 | | |

**Flags (p95 > +10 % in 2 of 3):** inventory grid and booking wizard grid. Both are explained.
- **Inventory grid:** R7 vs R7 swings −8.9 … +2.1. With the arms swapped (main in the R7 slot, R7 as "current"), R7 itself shows **+36.1 %** p95. The flag follows the slot, not the code.
- **Booking wizard grid:** this screen is bimodal on identical code. R7 vs R7 gives p50 +13.3 % / −68.3 % and p95 +23.2 % / −16.6 %; R7's own p50 ranges 62–254 ms between runs.
  - Swapped runs: main p50 −10.3 % / 0.0 %.
  - The request alone, interleaved 400 times on one scratch DB: volume copy R7 10.65 vs main 10.63 ms p50; a scratch copy of the preview DB (48-row block) 15.16 vs 15.36 ms (+1.3 %).
  - The flats router, inventory and pricing code is unchanged since R7.
  - A bisect over the 8 R8 merge points (12 rounds) shows no step: −30 … +27 % in both directions.

## Order-only lists
- Harness: 13 vs R7, against 8 in the R7-vs-R7 control.
- FIN: 10 vs R7, 189 in the control.
- These are tied sort keys only: the same rows in a different order.

## Deployment readiness (scan of 78e2b4c; NEW vs PRE-EXISTING since phase-release-7)
- **"BLOCKER" findings, all PRE-EXISTING, R7 shipped with the same lines:**
  - `services/audit_archive.py:47`: monthly copy-then-delete archive move.
  - `services/company_stamp.py:51`: settings superseded delete.
  - `services/ledger.py:425`: projection rebuild. ledger.py changed since R7 only by BK2's demand numbering lines.
  - `db.py:171-173`: TTL indexes. db.py +5 = owner_app_links indexes, no TTL.
- **WARN findings, all PRE-EXISTING:** CORS allowlist (unchanged); OWNER_BOOTSTRAP_EMAIL deploy env (live has it); test_credentials.md not ignored; setupProxy localhost fallback (dev only); dev.js deps / cold build; N+1 one-time migrations.
- **INFO, unchanged:** DEMO_AUTO_REFRESH unset; transitive ML packages.
- The scan said "no .gitignore"; that is wrong, `/app/.gitignore` exists and is unchanged.
- **NEW blockers: 0.** NEW in code: the owner-app routers, and OA2-r5's 15 s read-only `lane_keys_loop` (no write, no delete).

## Housekeeping
- **Environment restart:** ~05:34 UTC. All supervisor services restarted and `/var/lib/kkt_lab` was wiped. The lab shuffled run was lost at 98 % and re-run from scratch. Main and the preview were unaffected.
- **Lab-only script fixes, not product issues:**
  - The first scans step used the preview copy, which has no TS7303 / TS7404 / TS7505 companies. It was re-run with r7_scans' seeding.
  - My Q-252 script pointed at the removed `/root/oa2wt` and was re-run.
- **Workers:** at most 4; port 8095 was never touched; 8091 was used by one run at a time.
- **Timing:** no DB snapshot ran in 18:55–19:10 UTC and no matrix started in 18:25–18:30 UTC.
- **Evidence:** `evidence/` holds proofs, scans, speed logs and controls, lab JSONs, suites, the merge gate, deploy check and tools.
- **Lab scripts:** forkpack `r8_lab_scripts.tar.gz`.

## Publish
- **Safe to publish: yes.**
- **Republish, never Replace.** No new secret is needed.
- See `owner_notes.md` for the 3 post-publish checks.

## Final deployment health (08:55 UTC, main as published = code 78e2b4c + docs)
- **Deploy readiness:** 0 NEW blockers (list above).
- **Clean starts:** after the environment restart at 05:34 UTC, supervisor started the backend and frontend from the installed requirements.txt / package.json. Backend: `startup.phase` done, build 78e2b4c, running since then. Frontend: CI build clean.
- **Env:** no required env var missing; the required set is the same as R7.
- **`/api/health`:** status ok, db ok, build 78e2b4c. SERVED == FRESH (main.31717cfe.js).
- **Repo state:** `git status` clean after this docs commit, no merge in progress, no lab worktree left. No lab process is running (no r3_speed_ab, pytest, lab uvicorn or lab mongod), and port 8091 is free.
