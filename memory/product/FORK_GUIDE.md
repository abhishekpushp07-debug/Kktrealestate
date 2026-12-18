# FORK GUIDE: BillPe / KKT Constructions ERP (complete handoff; updated 2026-12-06 11:40 UTC for fork #2)

> **⭐ NEWEST STATE (2026-12-16): read [FORK_START_HERE.md](FORK_START_HERE.md) FIRST.** It has the current releases (12.0.0 to 12.0.4), the in-flight P14 L1, the app track, the rulings and the first-30-minutes checklist. Use this file for operations, traps and architecture detail.

Read this file first, top to bottom. It says where everything is, what is live, what is waiting, what comes next, and every trap already hit. Nothing here replaces the detailed files it points to; it ties them together.

## Security log
- 2026-12-10 15:18 UTC, what: while debugging /root/oa3a/gate.sh, `bash -x` traced `. ./.env` and printed PREVIEW values (JWT_SECRET, ENCRYPTION_KEY, EMERGENT_EMAIL_KEY, OWNER_BOOTSTRAP_PASSWORD, DEMO/TEST_PASSWORD) into this agent's own tool output.
- Scope: the agent log only. No file, commit, bundle or offbox upload holds them (grep of /root/oa3a, /var/lib/kkt_lab and the pocket dirs: 0 files). Supabase/SitePe keys were not in that file. Live (billpe.com) slots are separate and not affected.
- Decision (root): no rotation now. EMERGENT_EMAIL_KEY is Emergent-managed. ENCRYPTION_KEY must never be swapped without a re-encrypt plan (EL derives its pepper from it).
- Rules: never `bash -x` / `set -x` on anything that sources an .env; never `cat`/`env`/`printenv` the env into tool output; lab scripts read the keys they need by name only, and checks print names/counts, never values.

## WHERE I AM (live note, 2026-12-10 17:36 UTC)
- **2026-12-15 23:xx UTC — Release 12.0.0 (phase-release-12) on main.** R12a merged the chain (phase-bka5b), dl1, gt1, stp, wpf, wps and oabk (re-applied onto the BW1R pool) onto 314ddcb; gate: memory/qa/release12/release12_report.md; release notes: memory/product/RELEASE_NOTES_R12.md (LIVE1 first). Next: P14 BKA-LIFE pockets bkal1 → bkal2 → bkal3 from phase-release-12; pockets stay unmerged until R12b; main changes only through a gated fast-forward.
- **RELEASE 11 DONE (2026-12-12 10:55 UTC)**: main = phase-release-11 (f131247), then the forkpack commit 979adb2.
  - Contents: r11 802b01f (OA-DR + MX + MX-r2 + OADOC + OA-HL + b2 test fix), the Expo README English titles (a932193), the AP-UI2 mobile source (f131247).
  - Report: memory/qa/release11/release11_report.md. Bundle 198 MB; off-box 20261212T105046Z, restore-check OK.
  - Owner needs to Republish.
  - **Live = the deploy of 2026-12-14 ~08:33 UTC (billpe.com, health ok, 11.0.0, carries PH1 + PN1). Main since last publish: empty** (keep this list current, the next Republish ships exactly this):
    - website/server code: none since that deploy. (PH1 49fcffd: PostHog only on a listed path; PN1 7d030b8: PIN/lock-code bcrypt in a worker thread; both are live now.)
    - Expo: the first Android build is about to be generated. **Private = `in.bharat.hindu` / "Hindu"** (210a999; icon set: a gold Om on maroon #500718); **store = `com.kkt.owner` / "KKT Owner"**. The deployment's `EXPO_PUBLIC_BACKEND_URL` = https://billpe.com (owner confirmed). Tests only / docs / mobile source are not served by the website.
    - Off-box dev backup keeps **1** stamp by design (84351fc, 2026-12-09: preview and prod share one Supabase project; refuse over 10 % of the plan). The last stamp is 20261214T084746Z, restore-check OK (refs 129).
    - Tagged, NOT on main (they ship with R12, or R11.1 for WPF if the owner reports more than one company on live): phase-stp, phase-bw1, phase-oabk, phase-wpf (c37d98d: handler-level company filters, defense in depth), phase-bka1a (owner-app inventory read), phase-bka1b (Present + price preview), phase-wps (9bcd187: website project scope on 25 routes), phase-bka3a (869201b: owner-app customers + the writer lane), phase-bka3b (7770ef4: owner-app holds). bka3c is in progress (branch only, WIP 602d7e4).
  - Queue (owner ORDER, overview.md): D1 DL1, then D2 GT1, then D4 /privacy + /account-deletion, then B1 OA-BK (code + labs done on branch `oabk` 759c290, from r11; report /root/oabk/oabk_report.md; still to run: speed, volume, full suite), then C1/C3/C5 BKA, then D3 S1, then R12.

- main = Release 9 (phase-release-9) (+docs). (Was frozen at R8 until the R9 gate.) Tagged and unmerged: phase-bk3, phase-f2m, phase-a2x (2c7c054), phase-ob (84351fc), **phase-oa3a (2a510e9)**, **phase-p5t (e9498f1)**, **phase-ub5 (fa79357)**, **phase-gs (5cfb5d4, tools only)**, **phase-ob-r1 (d589589, tests only)**; reports memory/qa/phaseOA3a/oa3a_report.md, phaseP5T/p5t_report.md, phaseUB5/ub5_report.md, phaseGS/gs_report.md. R9 merge order: bk3 → f2m → a2x → ob → oa3a → p5t → ub5 → gs → ob-r1 (branch r9 in /root/r9wt; gate state /root/r9/). Restore everything from `/root/gr/kkt_branches.bundle` or offbox (`cd /root/obwt/backend && python -m tools.offbox_backup restore-check`).
- **RELEASE 9 DONE**: main fast-forwarded to bf99b37 = phase-release-9 (R8 + bk3 f2m a2x ob oa3a p5t ub5 gs ob-r1 + main docs). Report memory/qa/release9/release9_report.md. Preview restarted: served main.67262f1c.js == fresh. Next (root): independent preview pass, then EL → Android backend → S1 → OA-DR. SitePe waits for the key.
- Next: UB5 (website: universal book needs P5 rights; memory/product/phaseUB5), then R9 (memory/product/phaseR9; merge bk3→f2m→a2x→ob→oa3a→p5t(+ub5) on branch r9, heavy gate once, main by fast-forward only after all rows pass), then EL, Android backend, S1, OA-DR. SitePe waits for the owner's key.
- Pod restarts: keep every lab step ≤ 10 min and resumable; never `bash -x` on anything that sources .env (Security log).

## ⚠ AFTER RELEASE 8 (2026-12-09). Read this first
- **Release 8 = PASS, "safe to publish: YES".**
  - Tag phase-release-8 = 4dd911f → 78e2b4c (code). Main is 9bffa6a (docs/forkpack after the code).
  - Report: qa/release8/release8_report.md + owner_notes.md. The orchestrator offered the owner the publish button (Republish, never Replace).
  - **Whether the owner has actually republished is NOT yet confirmed.**
  - **UPDATE 2026-12-09 ~10:2x UTC:** the platform reports the owner DEPLOYED to production (billpe.com), so Release 8 is live. The 3 post-publish checks are not yet reported by him. **The freeze rule stays, by orchestrator decision:** main stays = the Release-8 content, so ANY Republish (e.g. when he adds the SitePe key) ships exactly the gated Release 8. R9 pockets merge into main only as a batch, right before an R9 gate.
- **Main stays FROZEN at the Release-8 content until the owner confirms that Release 8 is published.** Reason: if main moved, his next Republish would ship un-gated code.
  - New pockets live on their own branches cut from `phase-release-8`, in worktrees under /root, and are gated in the lab.
  - /app stays checked out on main (= R8), so a Republish at any moment ships exactly Release 8.
  - Once he confirms the publish, the finished pockets are merged into main with the MG method, then an R9 gate runs.
- **PARKED by the owner** ("Keep all this in memory, we will do it once sitepe.app is free"). Do NOT start these:
  - (1) **EL** Emergency Lock (6-digit lock / 10-digit unlock white curtain on the website + app, plus the company panic unlink, Owner/Super Admin, one confirmation);
  - (2) **हिंदू app OUTER** (5 deities rotating daily, a hidden keypad, the Private APK + Store variants);
  - (3) **Site Reports live** (the SitePe key via the secrets card + Republish). All Site Reports backlog items wait with it;
  - (4) **SR1** lint ratchet, and with it the SP simplification pockets (they need SR1's map).
  - Their full specs stay in MASTER_GUIDE (EL), §5 item 8 (the app) and phaseSR/.
- **Pod restart 2026-12-09 ~11:42 UTC** wiped /var/lib/kkt_lab, and with it the folders /root/old_wt3 (old oa2wt) and /root/cxwt, which the builder had moved there.
  - Proof: /root/gr/lost_check_20261209.md. No commit, file or path was lost. 4c88561 is in the fork3 bundle.
  - Lost were only 137 superseded pre-rewrite blob copies from cxwt, which GR had already decided against (main kept), plus the local .env/.lock extras.
  - **Rule:** never move anything into /var/lib/kkt_lab, because it is scratch. Run one lab gate at a time, because port 8065 overlapped with fin_golden. BK3 re-gated in full on 8ef26d5.
  - **Disk rule (F2M, 17:xx UTC):** the harness case "book:company.pdf" vanished (383 instead of 384) because POST /universal/books answers 507 DISK_LOW below 1.5 GiB free on /app, and /app shares its disk with /root. Keep **≤ 2 worktrees** on /root, and check that **/app has ≥ 2 GB free** before every harness run. A harness count below 384 is lost coverage, never a pass.
- **PLAN RESET (owner 2026-12-10: "Build the right plan, continue your job"; SitePe is no longer parked, and he is creating the KKT company + key on SitePe):**
  1. OA3a finish.
  2. P5T.
  2b. **UB5:** the website Universal book needs the P5 right (a gap for custom roles that hold Customer status without P5).
  3. **R9 release gate** (BK3 + F2M + A2X + OB + OA3a + P5T + UB5; F2M fixes a wrong live figure) → owner Republish.
  4. SitePe live connect (key via secrets card; contract re-diff first).
  5. EL.
  6. Android app outer (e1_expo_frontend_dev).
  7. App report screens.
  8. S1.
  9. OA-DR.
  10. SR1.
  - Test levels: golden_rules PRIORITY RULE (quality 1, expense 2).
- **Questions for the owner (ask ONLY when he visits; never block on them):**
  - Q1: Has Release 8 been republished? Did the 3 post-publish checks pass? → **Owner, 2026-12-09: "Publish done".** CLOSED. The owner declined all checking ("मुझसे checking मत expect करो, world best बनाओ"; see golden_rules DIAMOND RULES). Never ask him for checks again.
    - The orchestrator's own read-only probe, 2026-12-09 ~10:40 UTC: `GET https://billpe.com/api/health` → 200 `{"status":"ok","db":"ok", version 11.0.0, workers 1, startup done 10:07:55 UTC}`. Production hides /api/openapi.json (404), which is expected.
    - After the R11 Republish (2026-12-12, orchestrator probe): `GET https://billpe.com/api/health` → status ok, db ok, version 11.0.0, **build "unknown"**, uptime 73 s. Earlier probes didn't record `build`, so this is the first note of it. It's by design: server.py `_build_sha()` uses env BUILD_SHA, else `git rev-parse`, else "unknown", and production has neither. So the live build can't be read from /api/health; only `version` can.

    - Checks 2 (History "Same person ±30 min") and 3 (Owner app card / Site Reports "Not connected") need a signed-in production session, which is never done. They are covered by the R8 gate on identical code (release8_report rows for HA/HA-r1 and r8f1).
  - Q2: When is "sitepe.app free", so the parked 4 can start?
  - Q3: The SitePe key, when he has it (secrets card).
  - Q6 (OA3a, not blocking): the shipped Sales role has website Roznamcha (finance.roznamcha.view), so Sales sees the day's Cash/Account split. The booking and payment screens already show Sales the P5 split, by design. Should Sales keep the Roznamcha? (The owner app is stricter: CASH-DAY needs the P5 report right.) A "no" → a one-line role-baseline pocket. Live roles are not touched without his yes.
  - Q5 (OB, low priority): is the Supabase plan really Pro, 100 GB, as SUPABASE_PLAN_GB says? Preview and live share one project, so the off-box code backup keeps 1 stamp (≈174 MB, 0.16 %) and refuses above 10 % of the plan.
  - Q4 (A2X, not blocking): should Customer 360 (CUS-1) also show the money kept on a cancelled booking as a separate line, e.g. "Cancelled bookings se rakha: ₹X"? Today, by the documented rule, it is left out unless Statuses = Cancelled is ticked. A yes → a separate website-first pocket.
- **The R9 line (pockets that need no owner answer), in order. Each has its own branch from phase-release-8, its own docs and its own lab gate:**
  1. **BK3:** gap-free numbering for the 5 "server-error-only" series (customer code, lead, refund, waiver, service request), with the BK2 method. [phaseBK3/](phaseBK3/requirement.md)
  2. **F2M:** diagnose the FIN-2 first-of-month cheque-in-hand mismatch vs the old bank-receipts report (money correctness). Diagnosis first, then a fix pocket if real.
  3. **OA3a:** owner-app reports group 2 (CUS-1, SAL-1, UNI-BOOK, CASH-DAY, HISTORY), with the OA2 engine and proof depth.
  3b. **A2X (tests only):** the flaky CUS-1 statement test compares the same booking set. Option A, no product change. [phaseA2X/](phaseA2X/requirement.md) (REQ-1350…1353, Q-309, JRN-789…792). It runs after F2M, and the OA3a CUS-1 commit waits for its tag.
  3c. **OB (tools only):** an off-box code backup to Supabase (preview/test slot, private dev-backup prefix) after every tag, with a restore-check from Supabase alone. Owner 2026-12-09: "Supabase hai na tumko? Fir wha bhejo." [phaseOB/](phaseOB/requirement.md) (REQ-1354…1360, Q-310…311, JRN-793…797). It runs right after the phase-a2x tag, before OA3a.
  3d. **P5T (tests only):** the P5 scan test matches labels/keys/figures, not flat names (the villa flat "P5" caused a class-(a) false failure in A2X). [phaseP5T/](phaseP5T/requirement.md) (REQ-1361…1363, Q-312, JRN-798…800). It runs after OA3a, before S1, and must be done before the R9 batch gate.
  4. **S1:** capacity measurement and plan for 10,000 staff, without Redis (Redis needs the owner). Measurement only, no app file. It runs alone after OA3a. [phaseS1/](phaseS1/requirement.md) (REQ-1337…1349, Q-305…308, JRN-784…788). Next free ids: REQ-1429, Q-328, JRN-833, F-133. AP-UI done ([phaseAPUI/](phaseAPUI/requirement.md): glass folders, Light/Dark/System, cover arc swipe, contrast ≥ 14:1, bundle +0.59 %). Owner's design references (3 videos + 2 screenshots, 2026-12-11) are for the APP only, never the website. AP2 done (Expo report: Q-325 0 diffs, Q-326 10 calls). R11 plan: [phaseR11/](phaseR11/requirement.md) = OA-DR + MX + OADOC + OA-HL, then the gate. After R11: AP2b (the drill UI + catalog headlines + units in the app). AP1 done (iteration_83 7/7, real lock/unlock/panic). AP2 (the 10 report screens): [phaseAP2/](phaseAP2/requirement.md) (REQ-1412…1419, Q-325…326, JRN-826…829). Later: AP2b drill UI (after OA-DR is released), OA-HL catalog headlines (backend), AP3 Play-Store variant, and the APK device check. AP1 (Expo app, private variant): [phaseAP1/](phaseAP1/requirement.md) (REQ-1401…1411, Q-323…324, JRN-821…825). OA-DR: [phaseOADR/](phaseOADR/requirement.md) (REQ-1396…1400, Q-321…322, JRN-818…820). R10 gate: [phaseR10/](phaseR10/requirement.md) (a1a + el1-r1 + el2; REQ-1393…1395, Q-320, JRN-816…817). UB5: [phaseUB5/](phaseUB5/requirement.md) (REQ-1389…1392, Q-319, JRN-813…815), after P5T and before R9; it joins the R9 merge list after p5t. EL docs: [phaseEL/](phaseEL/requirement.md) (REQ-1370…1388, Q-315…318, JRN-807…812); the guessing rule was decided by the orchestrator under the owner's full authority (2026-12-10). R9 gate docs: [phaseR9/](phaseR9/requirement.md) (REQ-1364…1369, Q-313…314, JRN-801…806).
  4b. **OA-DR (after S1; spec to be written before kickoff):** an owner-app drill route. Since OA2 the app cannot open the rows behind a figure: no drill route exists, and the docs wrongly pointed to the website's /powerful/…/drill (the docs were corrected in OA3a). One route for all live reports, reusing the website drill engines, with the P5 scan, permission, cache, page/cursor and lane rules.
  5. **Backlog smalls:** the equal-date list tie-break (stable key; evidence also: FIN-2 drills in the FIN harness — 17 order-only lists in the BK3 run, 40 in F2M, same rows, tied sort keys, see qa/phaseF2M/f2m_report.md); TTL-vs-archive audit (report only, no deletion); the owner-app link notification; the Platform Console isolation badge. **P5-scan test hardening** (DONE in phase-p5t, qa/phaseP5T/p5t_report.md): `test_a3_inv.py::test_no_p5_viewer_gets_no_deal_figure_on_screen_drill_or_excel` scans free text, so it fails when a flat/plot NAME contains "P5" (villa "GGV · Villa Block P (Premium) · P5" in the source copy moves into rows ≤3 once earlier tests sell flats). It should match the known P5 label/figure keys, not free text, and skip flat/plot names. R8 fails the same in the sa shard_1 order. Not a leak: the live-like check found 0 P5/cash cells for 2 non-P5 people × 3 filter sets (qa/phaseA2X/a2x_report.md, evidence qa/phaseA2X/p5/, from /root/a2x/p5/). **Frontend calls a route the role cannot use** (found in the R9 independent pass, iteration_80, pre-existing, not in the R9 diff): the Reports hub as accounts.ao makes GET /api/catalogues → 403 (console "Failed to load resource"). Fix: skip the call when the permission is missing. **matrix unread cell — fix before the R11 gate** (tools-only): exclude background/seed alerts from Δunread (time-of-day); R9 code fails the same "manual bill paid × notifications" cell 1/3 at 10–12 UTC (R10 report row 5). ~~a1a jewels order dependence — must be fixed before the R10 gate~~ (done in R10, phase-a1a) (a tests-only pocket, done when it comes up): `test_phase_a1a_powerful.py::test_jewels_lazy_stable_concurrent_and_match_gallery_v3` fails when earlier tests in the same shard leave a project with towers sharing a jewel; EL1 added a test file, the 4-shard split moved, and the identical shard-2 file list fails the same on R9 code (/root/el1/sa2r9). Next to it: `test_b3_staff.py::test_r1_fake_xff_cannot_dodge_the_request_limit` flaked once in the EL1 sa (6× 201, no 429) and passed on re-run in the same order and alone — watch it.
  - Every pocket follows AGENTS.md (simplicity first).

---

## ⚠ FORK #4 HAPPENED (2026-12-06 ~18:29 UTC). Read this first, top to bottom
### A. What the fork did (checked by the orchestrator at 18:31 UTC, read-only)
- **Git:** main = ONE commit `cd3112c "post fork init"`, no branches, no tags. While the fork ran, /app/.git briefly had `index.lock` and no commits. Wait for `git log` to show the commit before you touch git.
- **What cd3112c holds (the whole working tree at fork time):**
  - the R7 app code;
  - the TF work that was uncommitted: `backend/tests/sample_hosts.py`, `tests/preview_url.py` and the 27 reworked test files;
  - docs: ce9a958, the 274ee97 auto-commit, and the 18:0x edits.
- **Preview:** https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com, env_slug now **`owner-app-restore--8bh5oyu4`** (before: `owner-pulse--9wex5o8j`). Backend on :8001. /api/health 200 and /api/openapi.json 200. uvicorn 0.25.0.
- **Host rewrite:** the fork rewrote the FULL host `owner-pulse--9wex5o8j.preview.emergentagent.com` into `owner-app-restore--8bh5oyu4.preview.emergentagent.com` in docs. That is why the old line 22 below now shows a mixed pair; read it as history. In the 3 test folders the orchestrator found **0 slug hits**, so TF worked in a real fork.
- **Survived:**
  - forkpack `sha256sum -c` OK (all 8 files);
  - /root intact: `/root/gr/kkt_branches.bundle` (14:04, main 95ea52b + bk2/oa1/oa2 4c88561 + 5 tags), `/root/oa2wt` (fork-#3 folder, dead `.git` pointer, clean at 14:05), `/root/old_wt2/` (fork-#2 archive, 569 MB), `/root/tf/` (TF logs, steps.md), `/root/HANDOFF_*.md`;
  - Mongo lab DBs: kkt_r5_src, kkt_volume, kkt_oa2_src, kkt_cx_src, kkt_oa2_diag, kkt_test_migtest. Preview DB = test_database.
- **Disk:** 2.7 GB free (73 % used). /app/.git is 176 MB.
- **Old ids:** 95ea52b, 4e207ce, 58f68c0, f624c50, 4c88561 and tag 7c1e1a2 now exist ONLY in the bundle and in tag messages.

### B. TF status at the fork (from /root/tf/steps.md)
- DONE:
  - helper + 27-file rework;
  - JRN-686 quick 167/167;
  - JRN-687/688 simulated fork (longer and shorter slug) 167/167 each;
  - JRN-689 grep 0;
  - JRN-690 ids 1582/562 identical (the control reproduced the 3 known failures);
  - full_sa 1588 passed / 0 failed;
  - full_rs 1589 passed, 1 failed = `test_connection_matrix_all_green` (the §8 flake).
- NOT DONE:
  - the flake rerun alone;
  - tag phase-tf;
  - tf_report.md;
  - bundle/forkpack refresh.
- Lab facts: SRC=kkt_oa2_src; kkt_cx_src is unusable (dup locks index → EXIT 4); test port 8091; port 8095 = the platform's fake_storage (never kill it); e1_tests are collect-only (they hit test_database).

### C. The order now (owner, after fork #4: "Guide do detailed. Kuch miss na ho", same plan). One pocket at a time, each with its own docs
| # | Pocket | Docs | Where | Output |
|---|---|---|---|---|
| 1 | **GR3** restore bk2 → oa1 → oa2 → r1 on cd3112c, prove each tag's tree vs the old bundle, regenerate forkpack | [phaseGR3/](phaseGR3/requirement.md) REQ-1235…1246, Q-277…279, JRN-714…720 | git only; main untouched outside memory/ | tags phase-release-7 (= cd3112c), phase-bk2, phase-oa1, phase-oa2, phase-oa2-r1; qa/phaseGR3/gr3_report.md |
| 2 | **TF wrap-up**: real-fork proof, flake alone, format gate + round3, tag | [phaseTF/](phaseTF/requirement.md) addendum REQ-1247…1250, Q-280, JRN-721…723 | main (test files only, if a change is needed at all) | tag phase-tf; qa/phaseTF/tf_report.md |
| 2b | **CM diagnosis** (added 2026-12-06 ~19:40 UTC): `test_connection_matrix_all_green` failed ALONE 2 of 3 on main (+1 booking / +₹42 L on Home & counters at "stage complete → bills"). Diagnose first: which write, and the Home freshness p95. Cause H (harness) / A (app, STOP) / B (background job) | [phaseCM/](phaseCM/requirement.md) REQ-1251…1256, Q-281…282, JRN-724…727 | lab copy; no tracked change | qa/phaseCM/cm_diagnosis.md → the orchestrator decides the fix (H/B = tests/tools on main, before the merges) |
| 2c | **CM fix**, DONE diagnosing: cause **A**. The 60 s read-model sweep, while on another company's turn, steals and deletes KKT's pending marks, so Home and the tower counters stay stale. Owner-approved app fix, decided by the orchestrator: company-scoped pending marks, and a mark is cleared only after a real refresh | [phaseCM/](phaseCM/requirement.md) "Fix" section REQ-1257…1266, Q-283…285, JRN-728…734 | branch `cm` from main, worktree /root/cmwt | tag phase-cm; merged LAST, after ka |
| 3b | **OA2-r2 stack gate fixes** (added after KA, 2026-12-07). KA DONE: phase-ka = 664e8eb → 936a06c; 0 dropped calls in 6/6 runs; speed, boot and diff pass. Its full suites found 3 failures inherited from the stack: (a) B023 in tools/lab/oa2r1_lab.py:130, deterministic; (b) 2 mc1 company-lock tests that fail only in shard-1 order. Fix (a); diagnose and fix (b) at the root; rebase ka onto the new oa2 | [phaseOA2r2/](phaseOA2r2/requirement.md) REQ-1267…1273, Q-286…287, JRN-735…739 | branch oa2 (+ ka rebased) | tags phase-oa2-r2, phase-ka-r1; merges then use oa2 = phase-oa2-r2 and ka = phase-ka-r1 |
| 3 | **KA** uvicorn 0.25.0 → 0.27.1 | [phaseKA/](phaseKA/requirement.md) (+ fork-#4 addendum) REQ-1209…1216, Q-265…269, JRN-693…700 | branch `ka` on oa2, worktree /root/kawt, own venv | tag phase-ka; qa/phaseKA/ka_report.md on ka |
| 4 | **Merges** bk2 → oa1 → oa2 → ka into main, ONE AT A TIME (§4c): restart preview, /api/health, SERVED == FRESH, the pocket's own tests, isolation proof 0 leaks, after EACH | §4c | main | tags phase-bk2-merged, phase-oa1-merged, phase-oa2-merged, phase-ka-merged |
| 4′ | **MG (current plan, replaces row 4)**: OA2-r2 DONE (phase-oa2-r2 = 8a83525; ka rebased = phase-ka-r1 bb2d44d, tip 5e3ad9f; full suites 1627/0 sa, 1629/0 rs). Merge bk2 → oa1 → oa2 (r2) → ka → cm, each with pre-merge-<x> tag, preview gate (health/SERVED==FRESH/openapi, a preview-DB write diff limited to the expected boot writes, own tests, static gates, isolation 0 leaks) and phase-<x>-merged. uvicorn is installed into the preview env only at the ka merge | [phaseMG/](phaseMG/requirement.md) REQ-1274…1281, Q-288…289, JRN-740…746 | main | 5 × phase-<x>-merged; qa/phaseMG/mg_report.md |
| 5 | **e2e_tester** on preview: BK2 + OA1 + OA2 + KA journeys, ≤ 8 rows, writes only in TS7101 (or TS7202/TS4821 when flats are needed), never in KKT | §4c.2 | preview | /app/e1_test_reports/iteration_N.json |
| 5′ | **e2e results after MG (2026-12-07):** iteration_74: 7 pass, 0 fail, 2 blocked (the KKT Owner had no staff phone/PIN). iteration_75: the Owner's phone/PIN was set through the product flow on preview only (KK0001 / 9876598001 / 482916); approve, key-once and revoke all pass. iteration_76: link, key-once and unlink→401 pass. **Real gap found:** a 140-concurrent burst from one device got about 29 × 503 OVERLOADED, because the global in-flight cap (loadshed 64) counts owner calls, so website calls could be shed too. **Pocket OA2-r4** gives the owner app its own lane. /me, the 5 reports by `code` (the catalog id is lowercase `fin-1`) and NOPE 404 are re-run after OA2-r4, in a 3rd authorised KKT preview cycle | [phaseOA2r4/](phaseOA2r4/requirement.md) REQ-1282…1288, Q-290…291, JRN-747…752 | branch oa2r4 from main → merged with the MG gate | tag phase-oa2r4-merged |
| 5″ | **OA2-r4 DONE**: phase-oa2r4-merged = d54acfe, main ebaabfd; burst 0 × 503 and website 2xx (lab 6/6 + e2e iteration 77). Then **OA2-r5** (fake tokens can crowd out the real Owner's phone: known-good lane, a tiny unverified sub-lane, a negative cache) → **TO** (nightly_heal order leak, already on main c91f62b; diagnose the exact leftover, plus 2 shuffled full runs) → the 3rd e2e owner cycle (/me, 5 reports by `code`, NOPE) → the Release-8 gate | [phaseOA2r5/](phaseOA2r5/requirement.md) REQ-1289…1295, Q-292…293, JRN-753…758; [phaseTO/](phaseTO/requirement.md) REQ-1296…1299, Q-294, JRN-759…760 | branches oa2r5, then to, each merged with the MG gate | tags phase-oa2r5-merged, phase-to-merged |
| 5‴ | **PAUSED for the owner's GitHub save (2026-12-08): main = 46472cd, clean.** OA2-r5 (ffd6fcf), TO (248d43e) and SR0 are merged; the preview build is 248d43e, healthy, SERVED == FRESH. Resume: /root/HANDOFF_PAUSE.md. Next, in order:
- (i) **HA pocket (new):** History "around" takes the 300 oldest rows, so a person with > 300 changes in the window doesn't see the clicked row in its own list. This is an R7 app bug; the shuffled suites caught it in test_b2_history. Fix the pocket way before the R8 gate.
- (ii) the 3rd e2e owner cycle (/me, 5 reports by `code`, NOPE 404).
- (iii) the R8 gate.
Known and accepted: the instant 401/429 carry `request_id: null`; a brand-new phone's link request shares the 2 unverified slots during a live fake flood (retries) | — | — | — |
| 6 | **Release-8 gate DONE: PASS** (2026-12-09 08:50 UTC; tag phase-release-8, code 78e2b4c; D1 fixed during the gate = r8f1 / phase-r8f1-merged; [release8_report](../qa/release8/release8_report.md), [owner_notes](../qa/release8/owner_notes.md)). Was: (§4c.3, same depth as R6/R7, vs phase-release-7). Full plan in [phaseR8/](phaseR8/requirement.md): REQ-1300…1306, Q-295…296, JRN-761…767, 15 checks. Runs after TO is merged AND the 3rd e2e owner cycle passes; main is frozen from then on | §4c.3 + phaseR8/ | lab copies | tag phase-release-8; qa/release8/release8_report.md + owner_notes.md |
| 7 | Tell the owner "safe to publish": **Republish, never Replace**, plus 3 post-publish checks | §1 | — | — |

### D. Rules for every pocket (the golden rules + the traps already hit)
- **OWNER, 2026-12-06 (after CM): "Never stop. I give you full authority. Always take all decisions yourself."** The orchestrator decides every fork in the road (including app fixes found by a diagnosis) with logic + the golden rules, writes the decision into the docs, and keeps going. It NEVER pauses work to ask the owner. The owner only acts on: Republish (never Replace), and secrets cards (SitePe key). A "STOP and report" in a pocket doc means "stop that pocket and report to the ORCHESTRATOR", who decides at once.
- Small, perfect pockets. One pocket never edits another pocket's files. Never touch what is built without proof of equal output.
- **No test data** (DS1/DS2/DS3 are PARKED by the owner). Never write to the KKT company or to test_database from lab tools.
- Commit after every step, and keep `/root/HANDOFF_<pocket>.md` + a resumable steps file current. Container restarts happen often and wipe /tmp and /var/lib/kkt_lab.
- ≤ 4 pytest workers (the preview Mongo ceiling is about 409 connections). 4 shards × 1 worker for full suites, both modes (sa + rs).
- After every new tag: `cd <pocket worktree>/backend && python -m tools.offbox_backup upload`, then `restore-check` (OB2, phase-ob2). Upload first checks that `/root/gr/kkt_branches.bundle` holds every local branch and tag of /app at its current SHA; if not it **rebuilds** the bundle from `--all` (with `--require-fresh` it **refuses**: "STOP: stale bundle …"). `python -m tools.offbox_backup --verify-only` only checks freshness (prints, exit 0 / 1) and **never uploads** — no Supabase call at all (OB2-r1; before r1 that flag name uploaded). It then does the secret scan, checks the preview project ref, and uses the private `kkt-devbackup` bucket under `preview/devbackup/`. It keeps 1 stamp and writes the manifest with `for_each_ref`, `ref_count` and `newest_tag`. The restore-check rebuilds every ref from Supabase alone and compares them with that upload-time `for-each-ref`. Only a **complete** stamp (its manifest + every listed part) is ever restored; a newer partial one (an interrupted upload) is reported "partial, ignored", cleaned by the next upload, and the previous good stamp is pruned only after the new one verifies complete. Report `ref_count`, `newest_tag` and `refs_missing: []`; the newest tag must be the one just made. **Never upload by hand.** (Before OB2 the tool uploaded whatever bundle file was there; the PAY1 upload of 2026-12-15 carried the stale BKA5a bundle.) If Supabase is down: log it in the pocket report, retry at the next tag, and never block the tag.
- Forkpack (`/app/memory/forkpack`: `format-patch phase-release-7..<top branch>`, stack_* lists, SHA256SUMS, proof the series rebuilds the top tree) lives on main, so it is refreshed only when main is unfrozen. While main is frozen the off-box bundle is the copy of every branch and tag.
- Builder slot: in this job only the instance name `web_app_dev` is allowed. If it dies, check git log + /root/HANDOFF_*.md first, then `cancel_subagent`. If the slot stays "held by a live instance", fork again (this section is the fix-up recipe).

### E. IF FORK #5 HAPPENS
1. Wait until `git -C /app log` shows the new "post fork init" commit (no `index.lock`).
2. `sha256sum -c` in /app/memory/forkpack. Read forkpack/README.md: its newest line says which base the series was made on and up to which tag.
3. Tag the new commit phase-release-7 (message: e82003a / a6bdb26 / 95ea52b / cd3112c). Re-apply the forkpack series with `git am --3way` (the GR3 conflict rule: code = branch side, memory/ = main side, a test file changed by both = keep both).
4. Prove each tag's tree vs `/root/gr/kkt_branches.bundle` in a scratch bare clone outside /app (the GR3 method).
5. Grep the 3 test folders for the old and new slugs (expect 0; TF made this permanent).
6. Continue the order in C from the first pocket without a tag.

---

## ⚠ IF FORK #4 HAPPENS (prepared 2026-12-06 ~18:05 UTC). HISTORY: fork #4 happened at ~18:29 UTC, see the section above
- **Why:** after the 16:25 UTC container restart, the builder slot "web_app_dev" got stuck: "stopped" but held. Cancel did not free it, and no builder could be started. Support suggested forking.
- **State at the moment of fork prep:**
  - main = ce9a958 (docs commit) on 95ea52b (phase-release-7).
  - TF is DONE BUT UNCOMMITTED in /app: backend/tests/sample_hosts.py + tests/preview_url.py and 27 reworked test files. full_sa 1588/0. full_rs: only the §8 flake test_connection_matrix_all_green failed (not yet rerun alone). Log: /root/tf/steps.md.
  - Branches bk2 → oa1 → oa2 (tip phase-oa2-r1 = 4c88561) are in forkpack (13 commits, proven to rebuild oa2^{tree} 8f7060dfac5e) and in /root/gr/kkt_branches.bundle.
  - No KA work has started. DS1/DS2/DS3 are PARKED by the owner; ignore phaseDS1/.
- **After fork #4:**
  1. **GR3:** same as GR2 ([phaseGR2/](phaseGR2/requirement.md)). Tag the post-fork commit phase-release-7. Its message names e82003a / a6bdb26 / 95ea52b. Note the fork commit will ALSO contain the TF files and the docs.
  2. **TF wrap-up:** check that the fork's host rewrite did NOT touch any test file. That is TF's whole point and is the real-world proof. Rerun the flake alone, run the format gate + test_round3, then tag phase-tf on the same commit (or on a small follow-up commit if needed).
  3. **KA:** ([phaseKA/](phaseKA/requirement.md)).
  4. **Merges** bk2 → oa1 → oa2 → ka.
  5. **e2e_tester**, then the Release-8 gate.

## ⚠ FORK #3 HAPPENED (2026-12-06 ~12:53 UTC). Read this first
- Main = one commit `95ea52b "post fork init"`, with no branches and no tags. Preview = https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com (env_slug `owner-pulse--9wex5o8j`).
- The fork rewrote `hindu-oa2-preview--14w2803g` → `owner-pulse--9wex5o8j` in tracked test files.
- forkpack `sha256sum -c` is OK. /root survived (fork-#2 worktrees, old_wt, bundle). The lab DBs survived. /var/lib/kkt_lab was wiped.
- The owner re-approved the same plan: GR2 (restore, [phaseGR2/](phaseGR2/requirement.md)) → OA2-r1 finishing → TF → merges → e2e_tester → Release-8 gate → "safe to publish".
- Next ids after GR2 + TF + KA + DS1 docs: REQ-1235, JRN-714, Q-277, F-112 (F-107 = TF, F-108 = KA, F-109/110/111 = DS1/DS2/DS3). Docs: [phaseTF/](phaseTF/requirement.md), [phaseKA/](phaseKA/requirement.md), [phaseDS1/](phaseDS1/requirement.md).
- Owner 2026-12-06 (later the same day): "Mujhe data nahi chiye bas tum kaam chalu kro". DS1/DS2/DS3 are PARKED. Nothing was built and no data was written; the docs are kept in phaseDS1/. The pipeline is back to TF → KA → merges bk2 → oa1 → oa2 → ka → e2e_tester → Release-8 gate.
- (history) Owner 2026-12-06: wants 200 customers / 5 projects / 20 towers (15–20 floors), step-wise connected, different tower stages, "perfect data", on LIVE, in a NEW separate TEST company. He chose the "safe way": DS1 = preview now (tool uses API + body dates only, so it can run on live); DS2 = Platform console "create TEST company / fully delete TEST company" in Release 8; DS3 = run the same tool on billpe.com after he publishes. Facts: live has no way to create a company while sign-up is off, no company delete (only suspend), X-As-Of is off on production (History shows the real entry time), 120 writes/min per user.
- OA2-r1 finding: uvicorn 0.25.0 keep-alive drop (encode/uvicorn#2243). Decision A: tag r1 with the note, then fix it in pocket KA (branch `ka` stacked on oa2, uvicorn → 0.27.1). Merge order: bk2 → oa1 → oa2 → ka.
- The steps below still apply. Read "fork #2" as "the last fork".

## ⚠ START HERE (fork #2, 2026-12-06): the first 30 minutes
The owner asked to stop and fork at 2026-12-06 ~11:30 UTC. Every builder has been stopped and no lab process is running. Nothing is merged into main since Release 7. Live billpe.com = Release 7, untouched.

1. **Check git first.** Run `git -C /app log --oneline | head -3; git -C /app tag`.
   - Fork #1 re-created /app/.git with ONE commit and dropped every branch and tag. Expect the same again.
   - If `phase-bk2` / `phase-oa1` / `phase-oa2` are missing, **restore the stack from `/app/memory/forkpack/`** with the exact commands in [`/app/memory/forkpack/README.md`](../forkpack/README.md).
   - The pack is gzip patches inside /app, so it survives a fork. It is proven: it rebuilds oa2's tree byte for byte.
   - `/root/gr/kkt_branches.bundle` (147 MB, full history) is a second copy, if /root survived.
   - Write a short `memory/qa/phaseGR2/gr2_report.md` (stack OK line, tags, any `am --3way` conflicts).
2. **Get the new preview URL** with `get_preview_url`, and update §2.
   - The fork may rename the preview, and it rewrites the preview host name in tracked test files and docs (§2, §8).
   - Re-check that `test_format_gate` and `test_round3` D4 fail ONLY on the known files.
3. **Start a NEW builder** (a new instance name; see §8 for the names used) on **§4b-r1 "OA2-r1: what is left"**, which is a small finishing task.
4. Then go on: TF tiny test-fix pocket → merges (§4c) → e2e_tester → Release-8 gate → tell the owner "safe to publish" → §5 roadmap. Never pause; the owner said "rukna nahi hai".
5. Speak to the owner in Hinglish + simple English. Ask no questions. Only tell him what he must physically do (Republish, a key, a device check).

---

## 0. Read these, in this order
0. `/app/memory/forkpack/README.md`: the fork-proof copy of every unmerged commit, and the restore commands (read it first if git lost the branches).
1. `/app/memory/product/FORK_GUIDE.md`: this file.
2. `/app/memory/product/golden_rules.md`: the owner's rules. These are law.
3. `/app/memory/product/overview.md`: the confirmed requirements, every feature F-1…F-103 and the phase log.
4. `/app/memory/product/MASTER_GUIDE.md`: the cross-track plan, covering multi-company, the owner app हिंदू (Track B), the emergency lock (EL) and capacity (S1).
5. `/app/memory/HANDOFF.md`: the architecture, the owner's locked decisions §5 and rules §10, from before this job.
6. `/app/memory/PRD.md`: the phase log, newest first.
7. `/app/memory/test_credentials.md`: every login, including the newest sections at the top.
8. Each phase's `requirement.md` + `journeys.md` under `/app/memory/product/phase*/`, and each phase's QA report under `/app/memory/qa/phase*/`.
9. Release reports: `/app/memory/qa/release3…release7/` (`releaseN_report.md`, `owner_notes.md`).
10. `/app/memory/product/HANDOFF_builder_lab.md`: the builder-level lab, gate, boot and merge scripts, copied from /root because **/root may not survive a fork**. Branches and tags are in /app's git, but **a fork drops them** (§2): keep the bundle `/root/gr/kkt_branches.bundle` fresh. Phase reports that exist only on branches (bk2_report.md, oa1_report.md, oa2_report.md) are read with `git -C /app show <branch>:memory/qa/phase<X>/<file>`. After a fork, run `git -C /app worktree prune` and re-add the worktrees.

---

## 1. The owner, and how he wants the work done
- He writes in Hinglish. Answer in plain, simple words; he is non-technical but very sharp.
- **Golden rules,** repeated in almost every message:
  - "Always work in small and perfect pockets."
  - "Work in a way such that editing or working in a pocket will not affect or disturb other pockets."
  - "Do not rush. Give your best."
  - "Be very, very sensitive to what we have already built."
  - "We are at the last phase … the world's lightest, most efficient, most powerful, ultra-capable platform … must be perfect."
- **Full authority (2026-12-04):** "I give you full authority … Take how much time it takes … Do not ask me any questions. Take all the decisions. Do not pause in between."
  - So: decide and continue.
  - Only tell him, without asking, about things only he can physically do: press Republish, add a secret key, check on a real device.
- **"Kya bola tha maine rukna nahi hai"** (2026-12-05): he was angry that work stopped twice when builder agents died.
  - When a builder stops, the orchestrator must notice and start a new builder immediately.
  - Check `get_agent_status` every time he asks for an update. Never answer "it's running" without checking the git log and the files.
- **Publishing:** he publishes when told "safe to deploy".
  - Always tell him to use **Republish, never Replace**, so data is kept.
  - Before he publishes he may ask for a pause and a "deployment readiness health check". Pause every builder, kill the lab processes, prove /app is clean, run the check read-only, then say safe.
- **Proof:** never claim untested work. Report honestly, including any Must/Plan misses.
- **10,000 users:** never claim 10,000 simultaneous users until S1 proves it.

## 2. Environments
- **Production:** https://billpe.com. No direct access. Production issues are fixed in preview, then he republishes. Production-only platform issues (env, domain) go to Emergent Support.
- **Preview:** https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com (env_slug **`kkt-erp-fork--2bt8g00f`** since fork #6 on 2026-12-18 ~20:27 UTC; Expo web https://kkt-erp-fork--2bt8g00f.expo.preview.emergentagent.com. Before that `kkt-realty--40ju7ct1` (fork #5, 2026-12-16 ~11:24 UTC; Expo https://kkt-realty--40ju7ct1.expo.preview.emergentagent.com), `owner-app-restore--8bh5oyu4` (fork #4, 2026-12-06 ~18:29 UTC), `owner-pulse--9wex5o8j` (fork #3), `hindu-oa2-preview--14w2803g`, and before the 2026-12-05 fork flat-ledger-11--18pq6xp9). The backend is on :8001, and the frontend is served by `node scripts/dev.js`.
- **Code:** /app (FastAPI backend `/app/backend`, React frontend `/app/frontend`, MongoDB).
- **Deploys auto-commit untracked files.** On 2026-12-05 the platform made commit `7709910 "Auto-generated changes"` on main (docs, test reports, e1_tests only; no app code change). Expect this after every publish.
- **A fork re-creates /app/.git with ONE commit; only the working tree and /root survive.** The fork of 2026-12-05 16:56 UTC left main = `a6bdb26 "post fork init"` and dropped every old commit, branch and tag (7709910, e82003a, c17c937 … are gone). Phase GR (2026-12-05) restored them from the /root worktree folders; old hashes now live only in tag messages. **Before any fork: merge, or `git bundle create /root/gr/kkt_branches.bundle --all` (and keep a copy outside /app), every unmerged branch.**
- **Expo preview (ops, orchestrator 2026-12-12):** the Expo dev server for `/app/mobile` runs on port 3001 and is **not under supervisor**, so a pod restart or a merge_check can leave it dead (502).
  - Check: `curl -s -o /dev/null -w "%{http_code}" localhost:3001` must give 200.
  - Start: `cd /app/mobile && (nohup /etc/supervisor/emergent-env-exec yarn expo start --port 3001 > /tmp/mobile.log 2>&1 &)`
  - `/root/merge_check.sh` now does this check after its restarts, starts the server if it isn't 200, and writes "Expo preview <code>" into its summary.
- **Expo dotslash cache (ops, orchestrator 2026-12-13):** every `expo start` re-downloads React Native DevTools into `/root/.cache/dotslash` (~400 MB). Once Expo answers 200 and no process has it open (`/proc/*/fd` check), delete it; `merge_check.sh` does this after its Expo check and writes "dotslash cache removed" into its summary.
- **Preview test fixtures (2026-12-15/16), all made through the website APIs and idempotent:** `backend/tools/r12_e2e_fixture.py` (TS7202 one-project user "R12 e2e scope guard" + a cheque in hand TS/2627/00015 + refund RF-2627-0002 on Q02H2, floor 3 added in TS7202 Q02T2 and TS7101 Q01T1) and `backend/tools/app_track_fixture.py` (KKT "ZZ App Sales NoP5" user/role, phone 9876500915, no phone link; AP-BK test bookings BK-2627-3375/3376 cancelled, refund 0, flats Available). Logins: test_credentials.md. **Lab copies are taken from the preview DB, so these rows are in every fresh copy.** Twins and FIN W-vs-A diffs compare copy against copy and aren't affected. The lab's people are picked by fixed emails (oa2_common `EMAILS`), never these. Any count against a frozen golden made before 2026-12-15 (tie-outs, row totals) must allow for them: KKT +1 user, +1 role, 2 more Cancelled bookings, +1 Active booking BK-2627-3377 ("ZZ App Test 3", C-1403) with up to 3 app payments and 2 cheques from the app pocket; TS7202 +1 user/role, +2 bookings (one cancelled), +2 payments (the Pending cheque + a NEFT), +1 refund, +2 flats; TS7101 +2 flats.
- **12.0.x app-blocking server fixes (root rule, 2026-12-16):** each fix gets its own small pocket from main. It must pass its Q, the targeted tests and one full suite. It is merged onto main **as a merge commit** (main carries the Expo track's mobile commits; never fast-forward over them and never touch /app/mobile), then merge_check (`FRONTEND == HEAD`), a backend restart, tag `phase-release-12.0.x`, and a backup plus restore-check. First one: **OABK-I1 → 12.0.1** (POST /owner-app/v1/books by Idempotency-Key, GET /books, Content-Disposition exposed). Lifecycle pockets (bkal*) rebase onto the new main when they touch the same files.
- **Frontend build must match HEAD on every release (R12a-r1, 2026-12-15).** Release 12 fast-forwarded main and restarted only the backend, so preview :3000 kept serving `main.8a088714.js` (built 17:58 UTC, older than `a6789d9`): `/privacy` blank, `/account-deletion` showed sign-in, no login-footer links. Fixed by `sudo supervisorctl restart frontend` (scripts/dev.js rebuilds when sources are newer than `build/`) → `main.cd770e43.js`, equal to a fresh build of `a6789d9` with the preview's env (`tools/served_build_check.sh`: SERVED == FRESH; public URL serves the same file).
  - Release procedure, every gated fast-forward of main: run `bash /app/backend/tools/merge_check.sh NAME` (repo copy; `/root/merge_check.sh` execs it). It restarts backend AND frontend, checks /api/health build == HEAD, runs `served_build_check.sh` (SERVED == FRESH), prints the main.js served on :3000 and on the public URL, and ends `FRONTEND == HEAD` or `FRONTEND STALE` (exit 1). A release is not done until it says `FRONTEND == HEAD`. Never restart only the backend after a fast-forward.
  - Hash note: a plain `node scripts/build.js` in a separate worktree gives a different hash (`main.0ef309c3.js`) because it runs without the supervisor's injected env; compare only with `served_build_check.sh`, which builds through `scripts/dev.js --build-only` as the preview does.
  - Production deploy (measure-only): `frontend/build/` is in `.gitignore` and the repo has no Dockerfile, compose file or deploy script, so a deploy cannot ship a committed bundle and must build the frontend from source (package.json `build` = `node scripts/build.js`). The platform's deploy build step itself is not in the repo, so which command it runs cannot be confirmed from the repo.


- **Git after fork #6 (phase GR5, 2026-12-18 20:31–20:47 UTC; fetched from `/root/gr/kkt_branches.bundle` of 08:50 UTC = off-box stamp 20261218T085040Z; the GR4 method):**
  - The fork left main = ONE commit `2019553 "post fork init"` (20:27:03 UTC; tree 9015f8d5 = 7bc905e5's tree + the lost platform auto-commits f667bb6e/d2eb0cf2's tester files + host rewrite + docs + an empty 0-byte root file `Web`). `git diff 7bc905e5 2019553` = 86 paths: memory/ 69, tester files + test reports 13, mobile/qa evidence 3 (host rewrite, even inside booking-id query strings), `Web` 1, **app code 0**.
  - All **203** refs other than main (81 branches + 122 tags) fetched into /app/.git at the bundle's exact SHAs (Q-1686: 0 missing, 0 other SHA). Lost for good (not in any bundle): f667bb6e, d2eb0cf2 (their files are in the tree) and the old mem1 8c1a18c6.
  - main = merge commit **193ebf49** (`merge -s ours --no-ff --allow-unrelated-histories 7bc905e5`): 1st parent 2019553, 2nd parent 7bc905e5 (release 12.2.1). Tree unchanged (`git diff 2019553 main` empty; status/unstaged diff identical before and after). Tag **phase-gr5** = tag object c8ee01e5 → 193ebf49. `git merge-base --is-ancestor phase-release-12.2.1 main` ok.
  - **mem1 rebuilt:** b4cbff28 on phase-gr5, only `backend/tests/test_ci_build.py` (byte-equal to the dead folder's copy; build.js unchanged). Worktree `/root/mem1wt` (sparse, .env copies, node_modules link). Dead folder `/root/old_wt6/mem1wt` (read-only, seal `/root/gr/old_wt6_seal.sha256` + `.links`; never run git inside); its leftovers in `/root/gr5/mem1wt_uncommitted/`.
  - Durable copies: OB2 stamp **20261218T204053Z** (ref_count 206, newest_tag phase-gr5, restore-check refs_missing [] sha_bad []; 1 docs commit past it); the 08:50 bundle kept as `/root/gr/kkt_branches_fork6_pre.bundle` until that stamp restore-checks. Forkpack now also holds `root/` (FK6 step 1).
- **Git after fork #5 (phase GR4, 2026-12-16 11:50–12:05 UTC; fetched from `/root/gr/kkt_branches.bundle` of 11:04 UTC, no patch series needed):**
  - The fork left main = ONE commit `f888570 "post fork init"` (tree e78e69a = 81dbceb's tree + the fork's host rewrite + docs; `git diff 81dbceb f888570` = 76 paths: memory/ 67, tester files 2, test reports 6, mobile/qa evidence 1, **app code 0**).
  - All **165** refs other than main (65 branches + 100 tags; 64 annotated, 36 lightweight) were fetched into /app/.git at the bundle's exact SHAs (Q-1662: 0 missing, 0 other SHA, 0 extra). Local refs now **167** = 165 + main + phase-gr4.
  - main = merge commit **e062b7c** (`merge -s ours --no-ff --allow-unrelated-histories 81dbceb`): 1st parent f888570, 2nd parent 81dbceb (old main = phase-release-12.0.4 line). Tree unchanged (`git diff f888570 main` empty). Tag **phase-gr4** = tag object 9359a96 → e062b7c. Old tags are reachable from main again (`git merge-base --is-ancestor phase-release-12.0.4 main` ok), so `git diff phase-release-12.0.4 main` works.
  - Key heads: bkal1 f7027f0 (P14 L1 draft, unmerged); phase-release-12.0.4 = tag e0f2b2a → b9a3d76. The preview backend still reports build f888570 (no restart in GR4; same tree).
  - Worktree: `/root/bkal1wt` on bkal1, rebuilt the HANDOFF_builder_lab §0 way (sparse, .env copies, node_modules link), clean. Dead fork-#5 folder: `/root/old_wt5/bkal1wt` (read-only, seal `/root/gr/old_wt5_seal.sha256` + `.links`; never run git inside). Its 6 uncommitted files are in `/root/gr4/bkal1wt_uncommitted/`.
  - Durable copies: bundle rebuilt by the OB2 upload (stamp **20261216T115434Z**, ref_count 167, newest_tag phase-gr4, restore-check refs_missing [] sha_bad []); the 11:04 bundle is kept as `/root/gr/kkt_branches_fork5_pre.bundle`. Report: `memory/qa/phaseGR4/gr4_report.md`.
  - **Next fork: the GR4 method is the one to reuse** while the bundle is the live line: fetch every non-main ref, then `merge -s ours` the old main onto the new "post fork init" after proving 0 app-code paths in `git diff <old main> <new init>`.
- **Git after fork #4 (phase GR3, 2026-12-06 18:49–19:05 UTC; rebuilt with `git am --3way` from `/app/memory/forkpack/` on cd3112c, 0 stops):**

  | Tag | Tag object | Commit | Older hashes (orig; fork #1; fork #3) | Branch |
  |---|---|---|---|---|
  | phase-release-7 | 296d616 | cd3112c | e82003a; a6bdb26; 95ea52b (tag 4cbbb65) | main |
  | phase-bk2 | 514c719 | 77d429b | c17c937; f77f19e; 4e207ce (tag 6e67061) | bk2 |
  | phase-oa1 | c9484f9 | 076e6f7 | f95a751; c38064f; 58f68c0 (tag 4ad7fec) | oa1 |
  | phase-oa2 | dbf8d3c | be43177 | aaa9f24; e083069; f624c50 (tag 031c136) | oa2 |
  | phase-oa2-r1 | 3b97a34 | 99c8f00 | (r1 old tip f025368, fork-#2 job); 4c88561 (tag 7c1e1a2) | oa2 (tip) |

  - cd3112c = R7 app code + the TF test work (sample_hosts.py, tests/preview_url.py, 27 reworked tests) + docs. GR3 proved class-d paths (app code/config) vs old 95ea52b = **0** (memory/qa/phaseGR3/gr3_report.md). Because main now carries TF, `test_format_gate` and `test_round3` D4 PASS on oa2 (GR3 sa + rs 123/0).
  - Stacked main → bk2 → oa1 → oa2, one commit each, then the 10 oa2-r1 commits on oa2: b593186, c4d709f, 5980ff1, d039bcf, ed64d31, 75ee48f, 9561585, 5a66f29, 6031f81 (lab edit, old f298f87), **99c8f00 = oa2 tip** (r1 report + evidence, old 4c88561) = `phase-oa2-r1`.
  - One worktree: /root/oa2wt on oa2 (sparse, skips `memory/qa/phase3r/`, .env copies + node_modules symlink), clean. No bk2/oa1 worktrees (add them only if a gate needs them).
  - Durable copy: `/root/gr/kkt_branches.bundle` (main + 3 branches + 5 tags; `git bundle verify` ok). Refresh it after every new tag: `git -C /app bundle create /root/gr/kkt_branches.bundle --all`. Older bundles: `/root/gr/kkt_branches_fork3.bundle` (rooted at the dead 95ea52b), `/root/gr/kkt_branches_fork2.bundle` (rooted at a6bdb26).
  - Archives (dead `.git` pointers: never run git inside): `/root/old_wt3/oa2wt` (fork-#3 folder, read-only, seal `/root/gr/old_wt3_seal.sha256` + `.links`; `cd /root/old_wt3 && sha256sum -c --quiet /root/gr/old_wt3_seal.sha256`), until Release 8 is published. The fork-#2 archive /root/old_wt2 was deleted on 2026-12-08 (root-authorised, seal check rc 0 first; OA2-r5 steps). The fork-#1 archive /root/old_wt was deleted by GR2. Reports: `memory/qa/phaseGR3/gr3_report.md` (fork #3: phaseGR2/gr2_report.md, fork #1: phaseGR/gr_report.md).
  - (history) After fork #3 (GR2) the same tags were 4cbbb65/95ea52b, 6e67061/4e207ce, 4ad7fec/58f68c0, 031c136/f624c50, 7c1e1a2/4c88561.
  - Fork #3 also re-formatted ~120 non-app .py files (tests/, frontend/scripts, memory/qa) and committed them into 95ea52b; no runtime app code changed. Details in gr2_report.md §5.
- **The fork also rewrote preview host names in tracked files** (`flat-ledger-11--18pq6xp9…`, `x.preview…`, `flat-ledger-11.preview…`, even some UUIDs in perf docs → `hindu-oa2-preview--14w2803g…`). On a6bdb26 this touched 22 test files outside memory/ (backend/tests ×14, tests/ ×8; no runtime app code) and ~100 docs. Side effect: `test_format_gate::test_backend_ruff_format_clean` FAILS on main and on every restored branch (5 test files now have lines ruff wants to re-wrap); the pre-fork trees pass it. Fix in a small tooling pocket (`ruff format` those 5 files) before the Release-8 gate.

- **12.1.0 (2026-12-16):** P14 BKA-LIFE (bkal3 = L1 + L2 + r1 + L3) and TFX1 merged `--no-ff` into main. Health 12.1.0, tag `phase-release-12.1.0`, note `memory/qa/release12/release12_1_0.md`. Next on main: AT2 → 12.1.1, then P15 SEC (sec1, sec2, flk1 → 12.2.0).

## 3. What is LIVE right now
- **Release 7 was published by the owner on 2026-12-05 (about 16:18 UTC).** Code = tag `phase-release-7`: old e82003a, after the fork re-created on main `a6bdb26` (the same code plus auto-committed docs and the fork's host rewrite, §2).
- Release 7 contains:
  - **BK:** booking numbers without gaps.
  - **CX:** the "Site Reports" button (SitePe, KKT only). It shows "not connected yet" until the SitePe key is added.
  - **OA0:** owner-app docs only.
  - **DR-off:** the demo nightly refresh can never start outside preview.
- **Release history:**

  | Release | Contents | Tag |
  |---|---|---|
  | R3 | B1/B1b role and per-report access, B2 Global History, B3 company code + staff phone/PIN | phase-release-3 |
  | R4 | B4 Supabase multi-part verified backup | phase-release-4 (c28ce7c) |
  | R5 | MC1 company guard/stamping, MC2 company creation (signup OFF on live) + Platform console, MC3 isolation proof | phase-release-5 (616c33b) |
  | R6 | MC3-r2 file-link fix, MC4/MC4-r1 "Cash" wording for non-KKT companies, ₹2 lakh band, Include/Ignore pop-up | phase-release-6 (53377cd), published 2026-12-04 |
  | R7 | as above | phase-release-7 (a6bdb26 after the fork; old e82003a), published 2026-12-05 |

- **Owner's post-publish checks** (from `qa/release7/owner_notes.md`):
  1. /api/health is ok.
  2. As Owner, Site Reports says "not connected yet", and normal staff have no Site Reports item.
  3. The next two bookings are +1 apart. The first new booking number may jump once (in the lab copy 3293 → 3375), because of numbers burned before BK.
- **Live settings to remember:**
  - `COMPANY_SIGNUP_ENABLED` has a live slot; sign-up stays closed on billpe.com (it opens only when the value is "on").
  - `DEMO_AUTO_REFRESH` has a live slot but is now inert because of DR-off.
  - `SITEPE_CLIENT_KEY` is NOT set yet; `SITEPE_BASE_URL` defaults to https://sitepe.app.

## 4. WORK WAITING TO BE MERGED: do this first after the fork
All of this is on branches inside /app's git, stacked in this order, NOT merged into main:

| Order | Branch | Tag | What | Status |
|---|---|---|---|---|
| 1 | bk2 | phase-bk2 (f77f19e; old c17c937) | Demand, credit note and site visit numbers without gaps (services/gapless.py; the 3 server-error-only demand paths moved too) | DONE, gated. Report memory/qa/phaseBK2/bk2_report.md on the branch |
| 2 | oa1 | phase-oa1 (c38064f; old f95a751) | Owner app हिंदू: link/approve/unlink, /api/owner-app/v1 link (POST/GET poll), unlink, lock-state, me; Settings → Owner app card; permission `ownerapp.phone.link` (alias `ownerapp.link`), default only on the Super Admin (Owner's) role; staff_auth.pin_check shared with B3 | DONE, gated. Report memory/qa/phaseOA1/oa1_report.md on the branch |
| 3 | oa2 | phase-oa2 (f624c50; older e083069, aaa9f24) → r1 on top, branch tip **4c88561 = phase-oa2-r1** (tag 7c1e1a2, 2026-12-06 14:07 UTC) | Owner-app pipeline + first 5 reports: FIN-1 Money Position, FIN-2 Collections, FIN-3 Dues & Ageing, INV-1 Flat Status Board, PRJ-1 Project Snapshot; catalog, reports/{id}, health, unlock; per-person cache ≤ 3 min; 120/min fair use; Report health button; folded history. r1: the owner app never slows the website (§4b-r1) | DONE, gated, tagged phase-oa2-r1. The 2 OA2 Must misses are MET by r1. Q-255b "0 dropped calls" is DEFERRED to pocket KA (uvicorn 0.25 keep-alive drop; branch `ka` on oa2, before the Release-8 gate). Report memory/qa/phaseOA2/oa2_report.md (r1 section) on the branch |

Worktrees: /root/bk2wt, /root/oa1wt, /root/oa2wt, re-created by phase GR from the restored branches (fresh `git worktree add`, .env copies, node_modules symlink; sparse: `memory/qa/phase3r/` is not checked out, to save ~110 MB each). /root/cxwt is the old CX folder (dead .git pointer, reference only). Pre-fork folders: /root/old_wt/ (read-only archive). Lab evidence: /root/oa2/gate3, /root/oa2/cm_iso. Restore evidence: /root/gr/.
- The restored branches keep main's version for 152 doc/tester/report files and the 22 fork-rewritten test files (listed in `memory/qa/phaseGR/gr_report.md`); everything else equals the pre-fork folders byte for byte (SHA-256 manifest, 0 unexplained).

### 4a. OA2 results
- Q-241: app figures equal the website's, 0 differences over 200 combinations (2,392 calls).
- Q-242: 0 P5 hits for a P5-less person.
- Q-244: largest page 59 KB.
- Q-245: isolation 0 leaks, 386 routes, owner-app cache A→B→A ok.
- Q-246: KKT harness 384 / FIN 396 / Q-96, 0 differences.
- All JRN-649…664 pass.
- **MUST MISS, Q-243:** FIN-3 cold 1157.9 ms on 1 worker (limit 822.3) and 835.1 ms on 2 workers (limit 818.4). Borderline; earlier runs passed.
- **MUST MISS, Q-248:** website p95 +16.5 % on 1 worker while 20 devices read reports (limit +15 %); +2.8 % on 2 workers.
- Plan miss, Q-247: wizard-grid p95 +44.7 % in 1 run only (noise).

### 4b-r1. OA2-r1: DONE (2026-12-06, fork #3 job). Tagged phase-oa2-r1 = 4c88561 (tag 7c1e1a2), NOT merged
- Finishing items closed:
  - dropped-call runs 6/6 on a fresh kkt_volume, 0×5xx;
  - gate_race 10/10 in-process + 3/3 HTTP, no leak;
  - r1 report section on oa2;
  - forkpack refreshed: 13 commits, proven to rebuild oa2^{tree} 8f7060dfac5e.
- **Known platform issue:** 4 calls were dropped in 1 of the 6 runs, caused by uvicorn 0.25.0 keep-alive (encode/uvicorn#2243, also pre-existing in R7 for any request over 5 s). Q-255b's "0 dropped" is DEFERRED to pocket KA (uvicorn → 0.27.1, branch `ka` on oa2).
- The text below is the status at fork #2, kept for history.

### 4b-r1 (history). OA2-r1: STATUS at fork #2 (2026-12-06 11:35 UTC). Almost done; NOT tagged, NOT merged
Docs: [phaseOA2r1/requirement.md](phaseOA2r1/requirement.md) (REQ-1180…1189, Q-252…257), [phaseOA2r1/journeys.md](phaseOA2r1/journeys.md) (JRN-671…678). Branch oa2 = **f025368** (8 r1 commits on top of e083069; list in `forkpack/stack_commits.txt`). Builder handoff: `/root/HANDOFF_oa2r1.md` (a copy is in `forkpack/root_lab_scripts.tar.gz`).

**What was built (owner-app code only; no website route or figure changed):**
- **COLD gate:** `OWNER_APP_MAX_COLD` (default 2) cold engine builds per process. Waits at most 5 s; the line `OWNER_APP_COLD_LINE` holds 20; then 429 `SLOW_DOWN`, Retry-After 5.
- **TURN gate:** `OWNER_APP_MAX_ACTIVE` (default 1) owner-app calls worked on at once per process. Waits 5 s; line `OWNER_APP_LINE` 200; then 429.
  - This, not the cold cap, fixed Q-248/Q-252: the 20 phones fire in lock-step bursts.
  - 1-worker website p95 change: +43 % (no gate) → +19.6 % (2 active) → +10.4…14 % (1 active).
  - All the env vars are optional, so there is no new required var.
- **Single-flight:** the ttlcache in-flight join.
- **Website-fresh reuse (REQ-1187):** the website's own fresh Powerful cache is reused without taking a cold slot.
- **FIN-3 profile:** engine 372–420 ms in-process, app shape + page ≤ 2.4 ms, HTTP cold ≈ website + 15 ms. The cost is the website engine's own; the old OA2 miss was noise.
- **Checked device key reuse ≤ 30 s** while the shared data stamp is unchanged.
  - Revocation is still instant (414289f): person active + company status are read fresh on every call, and there is no reuse for a person with a time-limited grant.
  - 2-worker proof of 5 causes × both directions: revoke, deactivate in Settings → Users, role tick off, ops suspension, ops deactivation. The very next call on the OTHER pid gives 401 LINK_REVOKED.
- **DEVIATION (honest, interpreted REQ-1185):** the async engine stays on the event loop, because Motor is loop-bound (proved: a second loop in a thread gives "attached to a different loop"). Only shaping and paging run in `asyncio.to_thread`.
- **Contract:** a "busy" note; `tools/owner_app_docs --check` green.
- **Tests:** tests/test_oa2r1_cold_gate.py (15 pass). Lab: tools/lab/oa2r1_lab.py.
- **Tooling:** golden.sh / fin_golden.sh record fixes (base2 + noise refreshed; GOLDEN_DB copies a lab DB when the volume archive is missing).

**Proof results (evidence: /root/oa2r1/gate/, /root/oa2r1/speed/, and untracked /root/oa2wt/memory/qa/phaseOA2/r1/ = `forkpack/oa2_r1_evidence.tar.gz`):**

| Check | Result |
|---|---|
| Q-252 load, 1 worker (Must ≤ +15 %) | +13.0 / +13.5 / +13.9 % ✓ (runs AFTER the revocation change; before it 13.8 / 13.9 / 14.6 in speed_pre_rv/) |
| Q-252 load, 2 workers | +3.8 / +4.3 / +4.8 % ✓ |
| Q-253/254 cold ≤ website p95 + 100 ms, warm ≤ 50 ms | all 5 reports, all 6 runs ✓ (FIN-3 app / website e.g. 848/828, 871/853, 882/862, 856/976, 871/870, 903/1014 ms; warm 12–18 ms) |
| Q-255a normal pace, 1/2/3 phones at once | 0 × 429 ✓ |
| Q-255b overload | 0 × 5xx; every 429 is SLOW_DOWN with Retry-After ✓ (e.g. 262 calls: 253 × 200, 9 × 429, max wait 5032 ms) |
| JRN-675 website during overload | every website request 2xx, 0 × 429 ✓ |
| JRN-672 single-flight | one build, identical answers ✓ |
| JRN-678 Report health | ✓ for all 5 |
| Q-256 tie-out | 200 combos, 2,392 calls, 0 differences, 0 P5 hits, max page 59 KB ✓ |
| Q-257 isolation | 386 GET routes, 0 leaks, 0 5xx, owner-app cache A→B→A ok ✓ |
| Q-257 harness / FIN vs phase-oa1 | 384: 0 differences (2 order-only, same as control); FIN 396: 0 differences (17 order-only; control 40) ✓ |
| Q-257 website speed, 3 runs | ok in 2 of 3; wizard grid p95 −18 / +18 / +1 % (noise) ✓ |
| Suites sa + rs (owner_app shards + static gates) | 95 passed, 1 failed in both = `test_format_gate` ruff, PRE-EXISTING from the fork rewrite ✓ |
| Live-like boot on kkt_r5_src | clean; expected writes = OA2's (ownerapp.phone.link permission, Super Admin gains it, empty owner_app_links + 5 indexes), no renumbering, Q-96 identical ✓ |
| OpenAPI | 200 ✓ |

**What is LEFT for OA2-r1 (give this to the new builder; small):**
1. **Close the "dropped call" check.**
   - The last builder suspected that under overload the server sometimes drops an owner-app call (client ConnectionError / CancelledError inside the gate). It was tracing this with `/root/oa2r1/dev/dbg_server.py` and `gate_race.py` when it stopped.
   - The traced run showed 0 cancellations and all PASS (`dev/dbg_vol.log`), so this is unproven, not a known bug.
   - Re-apply the uncommitted lab edit (`forkpack/oa2wt_uncommitted.diff.gz`). It counts dropped calls as status 0 = failure.
   - Run the overload 3 times on a fresh kkt_volume copy, 1 and 2 workers. Must: 0 dropped, 0 5xx, only 200/429.
   - Prove the gate semaphore can never leak when a waiting client disconnects (gate_race: the semaphore value returns to max, running = waiting = 0). Fix it in `routers/owner_app.py::_gate` if it can.
   - Commit the lab edit.
2. **Write the "r1" section** of memory/qa/phaseOA2/oa2_report.md: one row per JRN-649…664 + JRN-671…678 and per Q-252…257, with the numbers above. Commit the r1/ evidence folder.
3. Tag `phase-oa2-r1`. Refresh the bundle and `/app/memory/forkpack/` (`git format-patch --stdout phase-release-7..oa2 | gzip -9 > stack_r7_to_oa2.patch.gz`, plus stack_files/commits and SHA256SUMS).
4. Do not merge; report to the orchestrator.

### 4b-TF. Tiny test-fix pocket on main (after OA2-r1, before the merges)
- `ruff format` the 5 fork-rewritten test files: test_kkt_erp.py, test_phase_11b.py, test_phase_1_5.py, test_phase_8b.py, test_phase_c_refocus.py.
- Make the `test_round3.py` D4 (erp, host) pairs consistent again (test_d4_copied_preview_url_on_the_prod_site_stays_dormant_red, test_d4_matching_host_switches_on_preview_and_prod). Better: derive both halves from one constant, so a future fork rewrite cannot split them.
- Tests only; no app code. Prove it: format gate green, test_round3 green, nothing else changed. Write requirement/journeys under `phaseTF/` first (next ids: §9).

### 4b. (HISTORY) the original OA2-r1 brief, written before fork #1
Kept for reference. The status above supersedes it.
1. **Q-248, the app must never starve the website:**
   - single-flight per cache key;
   - a global cap on concurrent owner-app cold builds per process (about 2); requests over the cap wait about 5 s, then get 429 SLOW_DOWN with Retry-After; never queue without limit;
   - run sync/CPU-heavy engine work off the event loop (threadpool);
   - never throttle website requests.
   - Re-measure on 1 and 2 workers, 3 runs each, with the website-load control. Must: ≤ +15 % on both.
2. **Q-243, FIN-3 cold:** profile it. If the cost is the website engine's own, reuse the website's existing FIN-3 cache/read-model when it is fresh. Do no new maths, and keep Q-241 at 0 differences. Target: cold ≤ website p95 + 100 ms in 3 of 3 runs.
3. **Re-run only the affected proofs:**
   - tie-out Q-241/242;
   - isolation proof;
   - JRN-649…664 lab;
   - Q-243/Q-248;
   - suite shards that touch owner_app;
   - harness 384 vs phase-oa1 (fresh base).
4. **Side fix (test tooling only):** `golden.sh record` must refresh base2.json.gz; its noise list is stale, dated Dec 4.
5. Add an r1 section to oa2_report.md, tag phase-oa2-r1, and don't merge until the orchestrator says so.

### 4c. Then merge and release (Release 8)
1. Merge bk2 → oa1 → oa2(-r1) into main, ONE AT A TIME. After each merge:
   - restart preview;
   - check that /api/health shows the new build;
   - check SERVED == FRESH (`tools/served_build_check.sh`);
   - smoke that pocket's own tests;
   - run the isolation proof (0 leaks).
   - Tag each (phase-bk2-merged, phase-oa1-merged, phase-oa2-merged).
2. Run the independent `e2e_tester` on preview for the BK2 + OA1 + OA2 journeys (≤ 8 acceptance rows). Use non-KKT tester company TS7101 for any write; never create bookings or receipts in KKT.
3. Run the Release-8 gate (same depth as R6/R7), compared against phase-release-7:
   - full suites in both modes (4 shards × 1 worker);
   - Q-96 in both modes;
   - KKT harness 384 + FIN 396 with an R7-vs-R7 control (order-only lists are environmental);
   - volume tie-outs (CUS-1 1500 × 8, Q-137/151, dues job);
   - isolation proof on preview + the volume copy;
   - MC4 wording scans on Standard-English companies (owner-app and Site Reports pieces must be invisible there);
   - money tie-outs over 5 companies;
   - interleaved speed, 3 runs;
   - a boot on a live-like R7 copy as production (ERP_PUBLIC_URL=https://billpe.com, DEMO_AUTO_REFRESH=true), with the expected writes listed: the `ownerapp.phone.link` permission row, Super Admin role gains it, the empty `owner_app_links` collection + indexes, no renumbering, counters continue;
   - CI clean;
   - the deployment readiness check (NEW vs PRE-EXISTING);
   - no new required env var.
4. Tag phase-release-8, write qa/release8/release8_report.md + owner_notes.md in plain words, freeze /app, and tell the owner "safe to publish" with 3 post-publish checks.

## 5. Roadmap after Release 8 (the orchestrator's decided order)
0. **Owner rule 6, SIMPLICITY FIRST** ([phaseSR/](phaseSR/requirement.md)). SR0 (/app/AGENTS.md + CLAUDE.md, docs-only) lands BEFORE the R8 gate, right after TO. After Release 8 is published:
   - **SR1** the lint ratchet (C901/PLR091x + ESLint complexity/depth/length, baseline only goes down, no inline disables);
   - then **SP1–SP4**, one module per pocket (the owner-app lane → owner_app router → read_models → gapless), cutting LOC and branches 2–4x where honest, with byte-identical outputs;
   - after that, SP pockets alternate with feature pockets, ranked by the SR1 map.
   Every new pocket below follows AGENTS.md from day one.
1. **OA3a, owner-app reports group 2:** CUS-1, SAL-1, UNI-BOOK, CASH-DAY (P5 Day Book for KKT), HISTORY. Same engine and same proof depth as OA2 (tie-out vs website, P5 scan, isolation, cache).
2. **OA3b:** the remaining 23 catalogued reports (see docs/owner-app/REPORTS.md, 33 reports in total).
3. **EL, emergency lock** (MASTER_GUIDE "EL" section; the owner's wishes):
   - when locked, every screen goes blank/white for everyone, including the Owner and the हिंदू app (the app's `lock-state` answers locked; the 409 `LOCKED` code is reserved);
   - optional company code + phone to pick the target;
   - a 6-digit lock code and a 10-digit unlock code;
   - codes are never stored in plain text (secrets / one-way hash);
   - brute-force-safe;
   - the app PIN can never equal the lock code.
   - The exact rule must be written in plain words and told to the owner before it is built. He gave full authority, so decide and inform.
4. **S1 capacity:** prove (or plan) 10,000 simultaneous staff. Cover a load test, a sign-in burst design, workers (WEB_CONCURRENCY), Redis (Upstash, owner creates it; `REDIS_URL` via the secrets card), DB connection pools and indexes. Never claim it before measured.
5. **BK3:** gap-free numbering for the server-error-only series (customer, lead, refund, waiver, service request); project code needs nothing (see qa/phaseBK/number_series_finding.md).
6. **Tenant portal:** a customer portal for non-home companies (company code on the portal login; per-company host later).
7. **Company sign-up launch:** only when the owner decides. He sets the live value `COMPANY_SIGNUP_ENABLED=on` + Republish (owner_notes in qa/release6).
8. **Android app हिंदू:** built by a separate App Agent (Expo/Android), from docs/owner-app/ (README, REPORTS.md, contract.json, samples.json).
   - **Owner's decisions (2026-12-08). These replace the older opening notes below where they differ:**
     - **The order:** EL (server: curtain + codes + panic) → the app's OUTER (opening, keypad, link/PIN, lock, panic unlink, security) → the INNER (reports, added gradually; customer booking later).
     - **The opening:** 5 deities, Shiv ji, Vishnu ji, Krishna ji, Ram ji and Mata Durga.
       - The picture changes every 24 h (a daily rotation), and a swipe right/left shows the other 4.
       - NO visible login box. Touching a hidden spot opens the keypad (the orchestrator decides the gesture, e.g. a long-press on a fixed hidden spot, and tells the owner). The number/PIN is typed there.
     - **Security, top of the line:**
       - FLAG_SECURE (no screenshots or recents preview);
       - back to the deity picture the moment the app goes to the background;
       - the device key only in the OS secure store (expo-secure-store);
       - no plain-text cache;
       - wipe on unlink/lock;
       - the PIN can never equal the lock code;
       - no notification shows business content.
     - **Two variants from ONE codebase** (Expo app variants: app.config + build profiles, different package ids):
       - (P) **Private**: the disguise (deities, hidden keypad), installed as a private signed APK on the owner's own phones only. Google Play forbids decoy/hidden-function apps, so it never goes to Play.
       - (S) **Store**: the SAME app with no disguise. It opens openly as the company's business reports app, with an honest Play listing, a privacy policy and account deletion, and is published on Play Store.
       - Same server API and same reports. The variant changes only the outer shell.
   - Opening: Shri Ram Darbar / Hindu deity images (about 20, swipeable), no visible PIN box (the PIN is typed directly). (Superseded by the 5-deity daily rotation above.)
   - First link: company code + phone + PIN. Later opens: the person's own PIN.
   - FLAG_SECURE, offline view, unlink wipe.
   - Not built by the web builder.
- **Disk floor (orchestrator, 2026-12-11):** keep ≥ 2.0 GB free on /app before any harness or bundle step (the book-PDF guard alone needs 1.5 GB). The old fork bundles are off-box at `kkt-devbackup:preview/devhistory/` (a separate prefix, because every child of `preview/devbackup/` is read as a backup stamp). `kkt_branches_fork2.bundle` sha256 `a928813dcee0b93234971b66997ff98da331ebb2a8f5841f8aecf2b98090e9e1`, `kkt_branches_fork3.bundle` sha256 `fce691848ca5e185b7a1500f3438278a9635c282a62ef9db644cbc9640c11343`. Restore-check passed (download, sha256, `git bundle verify`). Script: `/root/oadr/hist_upload.py` (`CMD=upload|check`).
9. **Backlog (small pockets, the orchestrator picks):**
   - equal-date list ordering (tie-break by a stable key; the order-only diffs come from this);
   - FIN-2 first-of-month cheque-in-hand mismatch vs the old bank receipts report;
   - PRJ-1 cold timing; Building skyline timing; 768 px top-bar overflow;
   - the connection_matrix flake source (a stray booking write during a shard; the matrix passes alone 780/780);
   - TTL indexes (login_events 90 d, job_runs 30 d, notifications 90 d) vs the 24-month archive policy;
   - company_stamp `delete_many` of legacy settings → soft-retire;
   - clear the live `DEMO_AUTO_REFRESH` slot (belt and braces);
   - Site Reports: a friendly error instead of redirect-to-Home when its check hits a server error; a Home alert when SitePe stops connecting; per-person favourite SitePe reports;
   - owner-app: a website notification when a phone asks to link;
   - **DL1, deal label** (orchestrator, 2026-12-11; not in R11): FIN-1 "Total deal" = agreement + every other charge on the booking, including penalties such as `BOUNCE` (`reports_powerful/base.money_of`). UNI-BOOK "Total deal value" = agreement + agreement GST only (`price_model.three_totals`, REQ-440). On KKT preview they are ₹1,000 apart: 2 × ₹500 bounce charges (BK-2526-3862, BK-2526-3873). The plan is a label + tooltip change on FIN-1, website and owner-app wording, e.g. "Total deal (incl. charges)" with the definition note. No number changes;
   - **GT1, gate A5/A6 arguments** (orchestrator, 2026-12-12; tools only, not in R11): in the release gate's row 7 `p5_web` step, A4 ran but A5 and A6 exited 1 (IndexError: no server URL argument; they also need `DEMO_PASSWORD`). This happened in both R10 and R11, and each time a side script (`/root/r10/p5web.sh`, `/root/r11/p5web.sh`) re-ran them. The fix: the gate starts the server (`srv`) for `p5_web` and calls `a5_leak.py`/`a6_leak.py` with `http://127.0.0.1:8054` and `DEMO_PASSWORD` from `tools/_env`, then marks the step from all three exits, so R12 needs no side script;
   - **NT1, notifications paging** (orchestrator, 2026-12-12; product item for the owner to judge, not built): `GET /api/notifications` returns only the newest 100 (`min(limit, 100)`), with no cursor and no subject filter. A user with more than 100 newer alerts can't page back to older ones (the preview admin has 1,339 unread). Found by MX-r2: the 10:00–12:30 UTC alert burst pushed a fresh booking's own alerts off that page;
   - **S1-input, Powerful report compute on the loop** (orchestrator, 2026-12-13; capacity finding for S1/P16, not fixed now): in the OA-BK r1 speed lab (Q-252 set-up, 1 worker, volume copy), the control arm — 20 website users reading Powerful reports at 60/min — took website p95 from 47.9 ms to 4,800 ms (+9,920 %; reports hub p95 43 s). Powerful report compute runs on the API event loop of the single worker (production also runs `workers: 1`). Book builds are handled separately by BW1. Evidence `/root/oabk/speed_r1.json`;
   - **UB-PERF, Universal PDF render 59 s CPU** (orchestrator, 2026-12-13; S1 backlog, not optimized now): on the volume copy one Universal "all sections" PDF costs 59.1 s wall / 57.6 s CPU to render (`memory/qa/phaseBW1/profile.md`). BW1 moves it off the API loop into the shared export worker, but while it renders, every other export queues behind it (a quick Powerful export becomes a book job after 2 s);
   - **WB1, write bursts move the shared data stamp, so the report screens recompute** (orchestrator, 2026-12-14; S1 finding, not fixed now): in the BKA3a Q-1460 lab (Q-252 method, 1 worker, preview copy), 10 phones at 60 calls/min with 20 % customer creates (~120 creates a minute) cost website p95 +20.9 % (control +12.5 %; that tool run lost control creates to a duplicate-phone bug), then **+750 % app / +670 % website-only control** (307 / 277 creates). Every audited write moves ttlcache.data_stamp, so every cached report screen recomputes; the website's own writes cost the same. At the realistic 2 % mix: median +10.0 % (control +7.3 %). Next to UB-PERF and the grid cache (S1 input). Evidence: qa/phaseBKA3a/evidence (on bka3a).
   - **WPF2-scope, website project-scope gaps** (orchestrator, 2026-12-13; WPS fixed flat-card, inventory/summary, breakdown-preview + 22 more — see qa/phaseWPS/wps_report.md; what is left:). Found by /root/ka/tools/wps_sweep.py (read-only). Each needs the one-project-person probe (tools/lab/wps_ab.py pattern) before a fix, ranked:
     0. **first (orchestrator): the unprobed writes that take a project id**, because writes outrank reads: construction payment-plan-assignments POST, construction stage-sequence PATCH, visits POST, support notices POST;
     1. **no leak proven on the WPS copy** (the Owner's answer held no rows of the other project; probe again with data): construction upcoming-dues, files list, waivers waiver-register, messaging reminder-log (its query keeps the scope filter);
     2. **not probed:** demands calendar and visits availability (422 without their date params), cms `/{coll}`;
     3. by design (public, signed / platform): public project-cover / project-photo; admin hard-purge.
   - **IDEM1, website Idempotency-Key replays transient answers** (orchestrator, 2026-12-14; backlog, not fixed now): infra.IdempotencyMiddleware stores every answer below 500 as final, 401/403/409/429 included, so a website retry with the same key after a lock, rate limit or rights change gets the stale answer. Check whether the website frontend reuses keys on retry; if it does, align it with the app's table (docs/owner-app/README §16). Owner-app paths are exempt since BKA3a (the writer lane keeps its own store, per company + link + key).
   - **Grid cache (R12-load / S1 input)** (orchestrator, 2026-12-14): BKA1b Q-1456 met Must, not Plan (median +13.25 %). The tower grid (13 ms, 30 % of the phone mix) is the biggest remaining cost. It is a website-shared shape, so caching it needs care; not done in BKA1.
   - **WPF2, handler-level company filters sweep** (orchestrator, 2026-12-13; backlog, after WPF): 623 id loads on company-owned collections in routers/services (outside `platform()`) have no company filter of their own. Today they rely on the MC1 guard alone (safe while every collection is enforced). Fix them with `core.company_scope.company_match`, gate each batch on the all-observe isolation proof (lab only) plus an in-company A/B (method and tools: qa/phaseWPF/wpf_report.md, /root/ka/tools/wpf/). Ranked by sensitivity, by collection, from /root/ka/tools/wpf/sweep.py:
     0. first (orchestrator): `flat_cost.apply_many`, a pricing write that loads flats by ids with no company filter;
     1. money: bookings 84, demands 17, payments 10, waivers 8, refunds 6, bank_accounts 6, loan_repayments 2, cash_openings 1, contra_entries 1;
     2. customer data: customers 39, service_requests 19, leads 15, files 13, site_visits 12, portal_accounts 8, documents 6, uploads + media_uploads 10, generated_documents 4, messages/notices/notifications 8;
     3. sign-in and access: users 49, roles 14, owner_app_links 5, refresh_tokens + portal_refresh_tokens 3, staff_requests 1;
     4. inventory and pricing: flats 35, payment_plans 10, rate_cards 7, parking_slots 6, plans/assignments/templates ≈ 20;
     5. structure and masters: blocks 65, projects 50, flat_types 12, other masters ≈ 40;
     6. files built from data: report_books 8, exports 5, export_jobs 3, history_exports 3, report_presets 3.




   - a Cash-band summary for bookings near/over ₹2 lakh (non-KKT);
   - a Platform Console badge with the latest isolation proof;
   - the preview Mongo connection ceiling (about 409; tests use ≤ 4 workers);
   - owner-mentioned, not started: 12 more reports, a GST payment entry/report, a project (bank) loan report, the CA Audit dashboard (owner said "discuss with me before building"; draft in product/ca_audit_plan_draft.md).

## 6. The SitePe integration (CX), full facts
- Krishna Kant Thakur's construction company keeps the expense side on **sitepe.app**. BillPe (KKT Constructions) is its client.
- Contract source (public GitHub, read only): `github.com/abhishekpushp07-debug/Finalkkterp526feb`.
  - `docs/sitepe-client-portal-guide/README.md` + `screens/`.
  - `backend/client_portal/guide.py`, `door.py`, `ready.py`.
  - `backend/routers/client_portal.py`.
  - The repo is about 250 MB; fetch raw files, don't clone.
- `POST {SITEPE_BASE_URL}/api/client-portal/v1/open-link`:
  - header `X-SitePe-Key`; body `{staff_name ≤ 80, role ≤ 60, reports?[]}`;
  - answers `{url, expires_in: 300, one_time: true}`;
  - no `reports` means all reports turned On + the Universal Book; `[]` is refused.
- `GET /api/client-portal/v1/reports-catalog` returns the catalog only, with no figures.
- Errors: 401 bad key; 403 portal off / no site / no report On; 400 bad ids; 429 (30 links a minute per key); 5xx.
- The frame works only on billpe.com / www.billpe.com (SitePe's frame-ancestors). Any other host opens a new tab.
- The 15 report ids:
  - current-status, total-party-dues;
  - company-insights.suppliers / .parties / .site-suppliers / .site-parties;
  - dues-advance-book, site-cost, cash-day-book (shown to KKT as "P5 Day Book (SitePe)"), ledger;
  - subcontract.report, subcontract.cards;
  - real-stock-status, work-programme;
  - universal-book.
- BillPe side:
  - `/api/site-reports/*`, KKT only (other companies get 404);
  - role access section "Site Reports (SitePe)" with No access / All / single ticks; Owner/Super Admin always All;
  - Settings card with Check connection;
  - history rows;
  - the key and url are never stored or logged.
- **The owner must do later:**
  - On sitepe.app, make a testing company "KKT Testing" with a test client and site, and save the client's website as `billpe.com`. Later, in January, make the real client "KKT Constructions Pvt Ltd" under the real "Krishna Kant Thakur" company. Testing and real data must never mix.
  - Create a key (shown once).
  - The orchestrator then calls `secrets_request` for `SITEPE_CLIENT_KEY` (never collect it in chat). Then Republish, then Settings → Site Reports → Check connection → "Connected". This is JRN-623 (human).

## 7. Key architecture facts (for briefs)
- **Multi-company:** request-scoped company context. 112 collections are enforced by the company guard (MC1), with a 5-minute sweep re-stamping any company-less row. Per-company counters, indexes and storage prefixes. `tools/isolation_proof.py` + `tests/test_mc3_isolation.py` are permanent release gates.
- **P5 visibility (WP5, orchestrator 2026-12-14; a product rule, overview.md F-79):**
  - booking/payment screens → the booking and finance roles, by their route rights. Sales books deals with a cash part, and Sales/Accounts see the P5/Account split there;
  - company-wide P5 reports/books (cash-vs-account, Universal/UB5, P5 chapters) → the P5 right (`reports.cash_vs_account.view`) only;
  - owner-app Present mode → never;
  - the owner app follows the same rule. In BKA3c the app's `/sales/flats/{id}/price` + wizard get website parity (people with the booking right see and enter the split). bka1b's stricter Account-only price route is aligned there.
  - Booking-level P5 routes (where P5 lives; WP5 sweep, qa/phaseWP5): GET /bookings (list), /bookings/{id}, /bookings/{id}/ledger, /bookings/{id}/bundle, /bookings/{id}/cancellation-preview, /customers/{id}/panels, /customers/{id}/payments, /payments (list), /payments/demands, /demands/register, /dashboard (collections Cash), POST /flat-cost/{id}/price.
  - Backlog, for the owner to judge (not now): **C-idea**, hide booking-level P5 from roles that have view rights but neither booking create nor finance rights.
- **Home company:** KKT, which uses **P5** wording (never "Cash"). Account-only users must never see P5 data, labels, amounts, modes or hints. Other companies use Standard English ("Cash", "Cash Day Book"), the ₹2,00,000 cash band (warning only) and the booking Include/Ignore pop-up.
- **Report access:**
  - `services/report_access.may_open` / `may_export` (own codes + shared codes);
  - 30 Powerful codes `reports.fin1.view…`, 49 classic pairs `reports.r_<key>.view|export`, `reports.universal.view`;
  - role edits are kept by `services/rbac_baseline.py`.
- **Global History:**
  - `services/history.py`, `routers/history.py`, writer `write_audit`;
  - permissions `admin.history.view` / `admin.history.export`;
  - KYC/secrets are masked; no P5 rows for non-P5 users.
- **Staff login:**
  - company code + phone + 6-digit PIN;
  - `staff_auth.pin_check`, bcrypt;
  - 5 wrong → 15-minute lock per company + phone;
  - session_epoch ends old sessions;
  - client IP via `core/client_ip.py` (trusted hops).
- **Numbering:** booking (BK), demand / credit note / visit (BK2, on branch), receipts and tax invoices — all gap-free; the server-error-only series are still open (BK3).
- **Backups:**
  - Supabase multi-part (≤ 45 MB parts, SHA-256, manifest, read-back verify), kept up to 30 days, at least 2 verified;
  - restore tool `tools/restore_supabase.py`, which refuses to overwrite.
- **Platform console:** `/platform`, KKT bootstrap owner only; company-level metadata only; suspend/reactivate. Platform-only routes are denied to other companies.
- **Owner app:**
  - `/api/owner-app/v1/` (OA1 + OA2 on branches);
  - device key 256-bit, SHA-256 stored, delivered once;
  - revoke / deactivate / permission loss / suspension → 401 LINK_REVOKED on the next call;
  - same engine as the website (routers/owner_app.py calls the website engines, so services never import routers).
- **Ops/metrics** store route templates only, never raw ids or paths.

## 8. Traps already hit; don't repeat them
- **After every fork the preview host changes, so the ERP_PUBLIC_URL test slot must be updated or Supabase storage turns off on preview** (host self-check 404 → 503 on every sb: object). Seen 2026-12-17 (PPH1): the slot still held https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com; project photos, KYC, documents all 503 STORAGE_UNAVAILABLE. Fix: set the test slot to the current preview URL (secure card), restart the backend.
- **Disk: /root and /app are ONE device (nvme0n5, ~9.8 GB, with /data/db = the preview mongod on it too).** Heavy lab scratch (mongo copies/dumps, private mongod dbpaths, PDF/Excel outputs) goes on **/var/lib/kkt_lab** (overlay, ~26 GB, not durable). Worktrees stay in /root, **≤ 2** (≤ 3 only during a release candidate); a worktree is removed when its pocket is tagged. Below 1.5 GB free on /app the books answer 507 DISK_LOW (seen 2026-12-17: a gate run with 12 false failures at 1.1 GB free).
- **The connection matrix failed alone 2–4 of 6 (2026-12-06, fork #4)**. This was NOT a flake. The CM diagnosis found a real R7 bug: the 60 s read-model sweep, on another company's turn, consumes and deletes KKT's pending marks, so Home stays stale. The fix is in pocket CM, branch `cm`, merged last. Until cm is merged, the matrix can go red alone on main, at sweep offsets of about +84 s, +144 s and +205 s.
  - **CM DONE 2026-12-06:** tag phase-cm = b94b0c7 → 555746e (fix commit dd22b23; only read_models.py + test_cm_read_model_owner.py). Regression tests: main 5 fail → cm 7/7. Matrix alone 10/10. Freshness equal or faster. Suites, isolation and boot all 0. Trial merge onto oa2 is clean.
  - Q-284 decision (orchestrator accepts): the server-side flush p95 inside the HTTP probe was +8.6 % sa / +5.6 % rs, from 3–4 tail values under World-setup load. p50/p90/mean are within 0.4–2.2 %. The clean in-process bench is −4.9 %, and user-visible booking-to-Home is 2–7 % FASTER. The tail is re-watched in the Release-8 gate.
- **Load flakes on the full rs suite (seen in CM, 2026-12-06):** a3 `race_status` (block unit_counts) and b2 cursor count (audit count). Both pass alone 3/3 on main AND on cm, and neither touches read models. Rerun them alone.
- **Order-only test pollution (OA2-r2, 2026-12-07):** the first unscoped guarded query in a pytest process (e.g. test_index_audit `[bookings by block]`) runs `company_scope._boot()` and loads the lab DB's lock into module globals (MODES enforce, STAMP on, HOME); a test that drives the lock by hand must reset them in its fixture (fixed in test_mc1_company_lock on oa2 8a83525). Bisect with an in-process probe, under `-n 0` (xdist loadscope runs bigger modules first).
- **The builder's finish-tool lint flags `frontend/public/review/reports-plan/app.js`** (no-undef: inr, mlabel, hStacked). It is a false alarm: those are globals from charts.js, which loads first as a classic script. It is a pre-existing R7 file. Do NOT edit it; ignore the warning.
- **A fork wipes /app's git history** (2026-12-05): main became one commit `a6bdb26`; all branches and tags vanished, the worktrees' `.git` files pointed at a dead `/app/.git/worktrees/*`. Only the working tree and /root survived. Phase GR rebuilt the branches from the /root folders. Before any fork: merge or bundle every unmerged branch (`/root/gr/kkt_branches.bundle`), and never run git inside a worktree whose `.git` points at a missing directory.
- **The fork rewrites preview host names in tracked files**, even inside test fixtures (see §2). After a fork, diff the old folders against main before trusting "main = old release"; expect `test_format_gate` to trip on re-wrapped lines.
- **Container restarts kill builder agents** and wipe `/tmp` and `/var/lib/kkt_lab`.
  - Never keep work in /tmp. Use /root worktrees and commit often to branches in /app's git.
  - OA0 was once lost in /tmp and rebuilt.
- **Builder agents run out of context** on big pockets (web_app_dev_2 did, at OA2). Two more stopped silently (web_app_dev_3 and _4 died mid-gate).
  - Give builders SHORT, well-scoped tasks.
  - Tell them to write a /root/HANDOFF_*.md and message you if context gets tight.
  - When one stops, check git log + /root/<pocket>/ files, then start a new instance (`web_app_dev` tool, new instance name such as web_app_dev_6) with a full brief. A stopped instance's name cannot be reused unless it finished.
  - The live builder names used so far: web_app_dev (old, stopped), web_app_dev_2 (out of context), web_app_dev_3 and _4 (stopped), web_app_dev_5 (cancelled). **Fork #1 job (2026-12-05/06):** `web_app_dev` did phase GR (PASS), then died in the container restart of 2026-12-06 08:52 UTC during OA2-r1. `web_app_dev_2` resumed OA2-r1, finished the gates, then stopped silently at about 11:24 UTC while chasing the "dropped call" check. Both are cancelled. In a new job the names may be free again; if the tool says a name is "held by a live instance" after the agent stopped, call `cancel_subagent` on it and use the next free name (`web_app_dev_3`, …).
  - **Restarts happen often.** There was one at 2026-12-06 08:52 UTC. Builders must commit after every step and keep `/root/HANDOFF_<pocket>.md` current. Gate scripts must be resumable (steps.txt). That is what let OA2-r1 resume with no loss.
- **Preview Mongo:** a ceiling of about 409 connections. Run tests with ≤ 4 workers, 4 shards × 1 worker.
- **Disk:** the /app disk is about 10 GB, around 75–80 % used. DISK_LOW breaks PDF/Excel book tests. Lab scratch goes on overlay /var/lib/kkt_lab (not durable) or /root.
- **Lab tools must bind DB_NAME before import** and refuse if bound to the preview DB. Once, an MC3 run wrote derived rows into preview; append-only audit truth was kept.
- `mongorestore --drop` leaves collections the source lacks. Never edit a gate script while it runs.
- **The connection_matrix test flakes** in full shards (a stray booking write); it passes alone.
- **The `test_f5_project_statement_needs_project` baseline** sometimes fails; it is pre-existing.
- **Order-only list differences** in the harness/FIN come from tied sort keys after a restore. Always run a same-code control.
- **Speed numbers are noisy** on this machine. Use interleaved runs, 3 runs, flag only what is over in 2 of 3.
- **The deployment agent always says "fail"** with the same PRE-EXISTING findings:
  - .gitignore `.env` lines;
  - company_stamp delete_many;
  - TTL indexes;
  - demo reseed guard;
  - audit archive move;
  - CORS list;
  - dev.js transitive deps;
  - frontend/build gitignored;
  - media N+1;
  - onnx/redis transitive.
  None blocks a Republish. Compare each finding to the last live release.
- **e2e tester residue:** it creates tscheck roles/companies. Remove them only with `tools/purge_tester.py` (archive first) or the product's own delete with a history row. TS7101 has no free flats left; use TS7202/TS4821 or create flats in a tester company.
- **The KKT demo story** must not be touched by tests; the story chronology check is scoped to KKT.
- **The nightly_heal order failure (TO, 2026-12-08)** was class T, with two causes in the test file:
  - **The leftover:** mc2 leaves 13 companies. The private backend's start-up catch-up NIGHTLY_INTEGRITY (about 25 s after it takes the lease) writes an `integrity_last_heal` row for every company. The test read that per-company row **unscoped**; `find_one` follows the (key, company_id) index, so it got the lowest company id, often one of mc2's.
  - **A race:** the backend's own start-up `reconcile` and the catch-up also do the work the test checks.
  - **Fix:** read company keys with the company id, and wait for the backend's start-up and tonight's runs before checking. A pure 24 s sleep reproduced the race.
  - **Same class, not fixed:** `conftest.py:216` `story` and `test_phase5s_s4_stale_money.py:56` `catalogues_version`.
  - **Found by the TO gates (for a new pocket):** `test_b2_history::test_detail_record_story_and_around` fails in long runs. `GET /history/{id}/around` takes the 300 OLDEST rows (`services/history.rows_where`), so the clicked row is missing when its person made more than 300 changes in the window.
  - **Lab trap:** a shuffled file list must come from `files.txt`, never a glob that may catch a lab probe file.

- **LANE1 (phase-lane1, accepted 2026-12-14): the owner-app reader count is written w:1** (acknowledged by the primary, not journaled on a majority) — an accepted trade-off: it is abuse protection, not money. Caveat: on a replica-set failover, increments the old primary acknowledged but had not replicated are lost, so that minute's count can restart a few lower (a phone may get a few extra report calls once). Normal running: exactly 120 / minute across workers (Q-1493).
- **R12 backlog (root, 2026-12-14), nothing fixed yet:** **IMP1** (website, high): flat-pricing import confirm → 500 `KeyError: 'price'` (preview saves `price_paise`, confirm reads `price`). **Fixed in phase-imp1** (confirm writes `price_paise`; no migration — no flat or waiting batch carries `price`). **IMP2** (root, 2026-12-15; measure-only, later): an imported flat has no `price_source` and an "Imported price" breakup line; a manually priced flat has `price_source: manual` and "Manual price". First static read (WPF2a, not yet measured live): readers, reports and the booking path (bookings.py snapshot, services/discount.py list_breakup) copy the breakup as-is, so only the label differs there; inventory defaults `price_source` to None. **One path differs:** routers/flats.py manual price entry — for a flat without `price_source` (treated as "rate_card") whose breakup is not "Manual price", a later manual entry keeps the imported price/breakup as the rate-card price/breakup, and re-entering that price restores "Imported price" with `price_source: rate_card`; a manually priced flat keeps no rate-card price. So IMP2 is not label-only; prove it live, then decide. **Measured and fixed in phase-imp2:** 90 differences on the flat and the price screen (price source, label, kept rate-card price, wiped rate / rate card); an import price row now takes the manual entry's own flow (`manual_price_changes`, `price_source: manual`) → 0 differences; same `price_paise`; 0 imported flats existed, no migration. Rate rows are unchanged. **FLK1**: `test_connection_matrix_all_green` fails on untouched phase-bka3c (data-dependent), and `test_a3_status` flat race failed once in a slow shard, and (PDF1 suite, 2026-12-15) `tests/test_bw1_busy_export.py::test_a_busy_worker_turns_the_quick_export_into_the_same_file_as_a_job` → 500 "Event loop is closed" once after the shard split moved (an in-process test sharing an xdist worker; passed on re-run) — investigate all three at the R12 gate, never skip either. **RB1** (BKA3c). **PAY1** (BKA5a, website): `POST /api/payments/{id}/clear` and `/bounce` (and `/reverse`) do not call `ensure_project_access` — a one-project person can act on another project's cheque on the website; the owner-app wrappers check it. **Fixed in phase-pay1** (the three handlers call `ensure_project_access` after loading the payment). **WPF2** (website, measured in PAY1, not fixed; ranked in memory/qa/phasePAY1/pay1_report.md): refund pay, waiver approve / cancel (/ reject), parking detach act on another project's records; project loans, milestones, construction undo / plan, roznamcha undo unprobed (no lab record). **Fixed in phase-wpf2a:** refund pay, waiver approve / reject / cancel, parking detach, and the probe-proven loan schedule / disbursement / repayment done / move, milestone + construction undo, block / project stage sequence, plan unassign, booking plan change. Proven closed: milestone complete. Company-level (no project): cash opening / contra undo, company-wide loans.
- **METER1 (backlog for P16, ruled 2026-12-15):** the Q-252 meter's browse-only arm alone spreads ~16–17 points across trials (PDF1 Q-1551), so ±5-point Musts are weak. P16 designs a quieter meter: longer windows, more trials, pinned CPU or an otherwise idle box.
- **RO1 (open, ruled 2026-12-15):** PRJ-1 Excel "Data" rows in a different ORDER (same rows) on phase-ob2r1 after a PRJ-1 PDF — observed on one copy (A only); mechanism not established; not reproduced on a fresh copy. Guard test `tests/test_ro1_cached_rows_order.py` passes on both trees. BKA5b's bounded attempt (≤ 1 lab hour) was cut by the lab-volume wipe at ~60 min with no result, so RO1 stays open with the evidence (memory/qa/phaseBW1R).
- **BKA-LIFE L1 website observations (2026-12-16, recorded, not fixed: no security or money leak):** **WB-L1a**: the old `POST /bookings/{id}/agreement-signed` can never mark a `p5_first` booking. Its body has no paper field and REQ-535 needs the signed copy, so it gives 422 "Upload the signed agreement copy". This is by design ("also via the old action"). **WB-L1b**: `POST /bookings/{id}/other-charges/demand` cannot succeed on any current booking. The only other-charge line on a v2 booking is GST, raised at booking or by stage, so the route is refused 409 ALREADY_DEMANDED. Preview has 0 undemanded lines on Active bookings. A line stays undemanded only on a booking whose plan bills nothing at booking (the L1 gate makes one through Masters → Tower payment plans, "Lab: all on the last stage", on the lab copy: 19 real demands, website = app). The owner-app L1 routes pass both answers on unchanged. **WB-L1c → backlog TIE2 (website, not fixed in L1):** the FIN-2 insight "X brought the most: N %" picks by row order when two payment modes have equal shares, so two copies of the same data can read "Cheque" on one and "NEFT / RTGS" on the other (6 lines: FIN-2 JSON/PDF/xlsx × 2 people). The L1 gate's same-code control (two copies, the same L1 writes on the website only) shows the same 6 differences, so it is the data's tie, not L1. The website has no read route for agreement revisions: `agreement_revisions` is in the booking read, and `POST /agreement-revisions` is a write.

- **LIVE1 (live-fix, top of the R12a release notes):** live main 314ddcb's `reports_powerful/export_pool.py` has no crash or timeout handling — a worker killed while idle or mid-render (OOM, kill) makes every later CUS-1 statement book wait forever (measured: both > 20 s, never answered). Fixed by the chain's pool (BW1 crash/timeout + the PDF1 idle-kill fix); test `tests/test_live1_pool_kill.py`. Goes live with R12a.
- **PDF1 also:** the VOID watermark loads the PDF fonts itself (old: plain Helvetica on a fresh process, DejaVu after any PDF build in that process; new: always DejaVu).

## 9. How the orchestrator runs each pocket (keep the same way)
1. Load the `e4-product-spec` skill, then write `/app/memory/product/phase<X>/requirement.md` + `journeys.md`. Next free ids (after GR + OA2-r1 docs, 2026-12-05 fork): **REQ-1190, JRN-679, Q-258**.
2. Add the feature row (next **F-106**) and the order line to overview.md.
3. Brief the builder with:
   - read-first paths;
   - hard rules (where to work, frozen or not, no preview DB writes in lab, short commands);
   - the exact build list;
   - the proof list (journeys, Q-numbers, harness/FIN/Q-96 with control, isolation proof, interleaved speed, suites in both modes, live-like boot with expected writes, OpenAPI 200);
   - tag, report path, "do NOT merge".
4. Accept or send fixes (at most twice, then decide). Independent `e2e_tester` after the merge into preview (≤ 8 rows, seed facts, spec deviations, desktop).
5. Release gate → "safe to publish" → owner Republishes → post-publish checks.

## 10. Test logins (details in /app/memory/test_credentials.md)
- **KKT Super Admin:** admin@kkt.in / Kkt@12345 (also tscheck.b2owner@kkt.in).
- **KKT Owner:** the OWNER_BOOTSTRAP_EMAIL account (env only); mint a session with backend `tools/mint_test_session.py`.
- **Limited:** tscheck.cx.accountant@kkt.in / Kkt@12345 (Site Reports: 3 single reports).
- **No access:** accounts@kkt.in, sales@kkt.in, employee@kkt.in / Kkt@12345.
- **Non-KKT tester companies:**
  - TS7101 (phone 9876571001, PIN 582913);
  - TS4821 (9876501001, PIN 582913);
  - TS7202, TS7303, TS7404, TS7505 (Standard-English wording tests);
  - TS5325 "tscheck Epsilon" (has old booking gaps from before BK).

## 11. Secrets (check with `secrets_list`; never ask for a key in chat; use `secrets_request`)
- **App:** MONGO_URL, DB_NAME, JWT_SECRET, ENCRYPTION_KEY, OWNER_BOOTSTRAP_EMAIL/PASSWORD, SUPABASE_* (production uses a separate Supabase project, Mumbai Pro), CORS_ORIGINS, REACT_APP_BACKEND_URL.
- **Switches:** COMPANY_SIGNUP_ENABLED, DEMO_AUTO_REFRESH.
- **Optional:** SITEPE_CLIENT_KEY (not set yet), SITEPE_BASE_URL (optional), SUPABASE_PLAN_GB (optional, default 100), REDIS_URL (future, Upstash).
- **Integrations:** Emergent-managed Resend (email), Emergent Object Storage (files). WhatsApp/SMS are MOCKED by design (not configured). No AI/LLM (the owner opted out). Tally is file export only.

## 12. The very last state before fork #2 (2026-12-06 11:40 UTC)
- R7 is published (the owner deployed it on 2026-12-05). billpe.com is untouched since then.
- **Done in the fork #1 job:**
  - Phase GR restored bk2 / oa1 / oa2 + tags after fork #1 wiped git (report `memory/qa/phaseGR/gr_report.md`, PASS).
  - OA2-r1 built and gated; the numbers are in §4b-r1. Its two old Must misses are now met.
- **Not done:**
  1. OA2-r1 finishing items (§4b-r1 "What is LEFT": the dropped-call check, the r1 report section, the tag, the forkpack refresh).
  2. TF test-fix pocket (§4b-TF).
  3. Merges bk2 → oa1 → oa2 (§4c).
  4. e2e_tester on preview.
  5. Release-8 gate.
  6. Tell the owner "safe to publish".
  7. Then the §5 roadmap.
- **Working state at the freeze:**
  - Branch oa2 = f025368, plus 1 uncommitted lab edit and the untracked r1 evidence. Both are saved in `/app/memory/forkpack/`.
  - main = a6bdb26 + uncommitted docs only (FORK_GUIDE, HANDOFF_builder_lab, overview, PRD, phaseGR/, phaseOA2r1/, qa/phaseGR/, forkpack/). The platform will auto-commit these.
  - No builder is running and no lab server is up.
  - Scratch DBs that may still exist: kkt_r1_vol, plus the lab DBs listed in HANDOFF_builder_lab §1. Drop kkt_r1_vol once OA2-r1 is tagged.
  - Disk: 1.7 GB free. /root/old_wt (1.1 GB, the fork #1 archive) can be deleted after Release 8 is published; that frees space.
- **The owner's last message:** "Roko. Guide banao fork krna hai. Guide me detail rkhna kya hua kya bacha hai" (stop, make a detailed guide: what happened, what is left).
- **Before that** he approved the Release-8 plan: "Yess. Dont ask me anything ever. I trust you. I give you full authority … small and perfect pockets … be very, very sensitive to what we have already built."
- **First actions in the new fork:** follow "⚠ START HERE" at the top of this file.
