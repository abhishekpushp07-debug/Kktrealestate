# ⭐ FORK START HERE: BillPe / KKT Constructions (written 2026-12-16 ~10:45 UTC, before the fork)

> The first file to read after a fork. It is short on history and complete on state. Deep detail lives in **FORK_GUIDE.md** (operations, traps, architecture), **MASTER_PLAN.md** (the phase plan, with the "REVISION 2026-12-15" at the top) and each `phase*/requirement.md`.
> If anything here disagrees with FORK_GUIDE's older sections, **this file wins** (it is newer).

> **FORK #5 HAPPENED (2026-12-16 ~11:24 UTC). Orchestrator's read-only check at 11:25–11:35 UTC:**
> - git: main = ONE commit `f888570 "post fork init"`, no branches, no tags (a `git gc` ran for ~1 min first; wait for it). Work is NOT lost: `/root/gr/kkt_branches.bundle` (11:04 UTC) holds main 81dbceb, bkal1 f7027f0 and every tag (166 refs + main); off-box stamp 20261216T110506Z is the same set.
> - `git diff 81dbceb f888570`: 76 paths, no app code (tester files, test reports, memory/ docs + the fork's host rewrite, mobile/qa evidence).
> - New preview: `https://kkt-realty--40ju7ct1.preview.emergentagent.com`, env_slug **`kkt-realty--40ju7ct1`**, Expo `https://kkt-realty--40ju7ct1.expo.preview.emergentagent.com` (200, title "Hindu"). /api/health 12.0.4. Disk 3.9 GB free.
> - Survived: /root (lab scripts, HANDOFF_*.md, bundle), the Mongo data (preview test_database + lab DBs), `/app/memory/test_credentials.md` (314 lines). `/root/bkal1wt` has a dead `.git` pointer.
> - Handoff-summary corrections: "IMP1 KeyError" is already fixed (phase-imp1); the `e1_tests/test_tscheck_apt_owner_app_track.py` version check (12.0.1/12.0.2) belongs to the tester and gets fixed in its next run.
> - **Done since the fork:** GR4 accepted (main e062b7c + docs 2941049/27b3188, stamp 20261216T115434Z). **P14 L1 PASSED** (tag phase-bkal1 → 3a6e069, stamp 20261216T134136Z, report memory/qa/phaseBKALIFE/bkal1_report.md on bkal1; one fix 82c82b8 makes the refusal order equal the website's). Orchestrator ruling: an out-of-scope attempt spending the PIN stamp is ACCEPTED (D3: one stamp per attempt that reaches the handler, same as BKA5a POST /payments). Next: TFX1 (test fixture), then L2 waivers.
> - **Owner 2026-12-16: KKT first, then launch** (MASTER_PLAN "REVISION 2026-12-16" is binding). KKT = ERP L3 → 12.1.0 → P15, the app P28–P31 (private APK), R12b-K, then the CW customer website (no owner content yet). Launch = P16 + the Play Store app + the Startup/SaaS edition. The owner said: take every decision yourself, never stop to ask.
> - **2026-12-17 progress:**
>   - **12.1.0** released: P14 L1–L3 + TFX1; e2e iteration_89 10/10.
>   - **12.1.1** released: AT2, `/me.rights` + the `--p28` fixture, ZZ App Test 4–7 = BK-2627-3378…3381.
>   - **AP-LC (P28) accepted:** tag phase-aplc → effe4c01, mobile/ only; e2e iteration_90 15/15.
>   - **Queued on web_app_dev as release 12.1.2:**
>     - TRF1 (P0: the booking's flat label stays the old flat after a transfer/swap; website + app);
>     - AGR1 (`/actions` offers agreement_signed on p5_first bookings, where it always 422s);
>     - AT3 (`/me.user_id` + `--p28b` fixture).
>   - Then SEC2 → FLK1 → 12.2.0. SEC1 was in progress.
>   - **App follow-up AP-LC-r1**, after 12.1.2:
>     - grey out Approve on your own waiver (by user_id);
>     - JRN-1103 on ZZ 8 (or declared);
>     - THEN the orchestrator runs `--p28-cleanup`.
>   - **P29 must also look at:** the app logs several 429s at every load on preview (a burst of calls at start?).
> - Plan: **GR4** (phaseGR4/: fetch the bundle, join main with `merge -s ours` so no file changes, rebuild the bkal1 worktree, new off-box stamp) → the P14 L1 gate from scratch → the rest of §4.

---

## 0. The first 30 minutes after the fork (do these in order, read-only first)
1. Read this file top to bottom, then FORK_GUIDE.md §1 (the owner), §2 (environments), §7 (architecture), §8 (traps), §9 (how pockets are run).
2. Check the state. **Do not change anything yet.**
   - `cd /app && git log --oneline -5` should show main = **b9a3d76** (release 12.0.4), or a later docs-only commit on top of it.
   - `git tag -l 'phase-release-12*'` should list 12, 12.0.1, 12.0.2, 12.0.3, 12.0.4.
   - `git branch` should include **bkal1** (P14 L1, unmerged).
   - `curl localhost:8001/api/health` should show version 12.0.4.
   - The preview web URL and the Expo URL (§2) should each answer 200. If Expo is 502, run `bash /app/backend/tools/merge_check.sh`.
   - `df -h /app` must show ≥ 2 GB free.
3. **If branches or tags are missing** (a fork that copied only main): restore them from the off-box bundle with the OB2 tool (`backend/tools/offbox_backup.py` restore / restore-check; FORK_GUIDE §D). The newest complete stamp holds every branch and tag. Never restore over main without comparing it first.
4. **If `/app/memory/test_credentials.md` is missing** (it is gitignored): get it back from the off-box forkpack (§7). Failing that, re-run the idempotent fixture tools (`backend/tools/r12_e2e_fixture.py`, `backend/tools/app_track_fixture.py`) and rebuild the file from their output. Never put passwords in git.
5. Tell the owner in 3–4 Hinglish lines where things stand (§3), then **continue the plan (§4) without asking**. The owner has given full authority.

## 1. The owner and his rules (non-negotiable)
- Owner of KKT Constructions. Non-technical. Write to him in **simple Hinglish (Roman Hindi + English)**, short, with no jargon. He wants: "Don't stop, don't rush, you are my CTO, take all decisions, don't ask me".
  - So: never stop to ask for approval of things you can decide.
  - Only things only he can do go to him: deploy, Save, an APK build, phone checks, secret keys through the secure card.
- **Golden rules:**
  - quality first; cost efficiency equally important but never at the cost of quality;
  - small, isolated pockets (one pocket never disturbs another);
  - **Republish, never Replace**;
  - never invent requirements;
  - never weaken security or tests to get green;
  - evidence before every claim;
  - be very sensitive to what is already built.
- **Diamond rules:** in practice, follow the website's own logic (reuse handlers, never re-implement money rules); prove app = website with twins; P5 ruling B (§6); KKT is read-only in tests (test companies TS7101, TS7202, TS4821; KKT preview writes only for app-track fixtures, recorded); and never put a secret in chat or in git.
- The owner's priority order (2026-12-12, re-confirmed):
  1. finish the KKT ERP (server) first;
  2. then the full KKT app on it;
  3. then the guide plus the APK;
  4. then the KKT customer marketing website;
  5. later the startup/SaaS edition.
  The R12a/R12b split (§4) lets the app start early without breaking this order.

## 2. Environments
- **Preview (dev, where we work):** web `https://kkt-realty--40ju7ct1.preview.emergentagent.com`; Expo web `https://owner-app-restore--8bh5oyu4.expo.preview.emergentagent.com`; env slug `owner-app-restore--8bh5oyu4`; OpenAPI at `/api/openapi.json`.
  - These URLs will change if the fork gets a new slug. Get the new ones with get_preview_url.
- **Production: https://billpe.com.** Agents have no access. Only the owner deploys.
  - On 2026-12-16 ~06:00 UTC the owner deployed **12.0.2** ("Web only"). Live health: 12.0.2, transactions ON.
  - **12.0.3 (PRS1) and 12.0.4 (BKS1) are on main and gated, but NOT live yet.** Tell the owner they're ready. He deploys when he likes ("Publish → Web only").
- Preview Mongo has **no transactions** (ordered writes + compensation). Production has multi-document transactions. Behaviour that differs between the two is documented (RB1).
- **Pod restarts** happen often. They wipe `/var/lib/kkt_lab` and `/tmp`, stop Expo (502) and can kill a running agent. `/app`, `/root` and the off-box storage survive. After a restart: merge_check, rebuild any lab from scratch, and never count a cut run.

## 3. Where things stand (2026-12-16 ~10:45 UTC)
### ERP / server: releases on main (each gated: full suite + merge_check FRONTEND == HEAD + off-box backup; R12 also ran the heavy gate + the independent e2e)
| Release | Tag → commit | What |
|---|---|---|
| 12.0.0 | phase-release-12 → a6789d9 | R12a: the whole chain merged (owner-app sales/present/customers/holds/booking create/bookings read/payments/documents/books; LANE1; PAY1; IMP1/IMP2; WPF2a; OB2/OB2-r1; BW1R; PDF1; BKA5b) + DL1, GT1, STP (Privacy/Account-deletion), WPF, WPS, OA-BK. LIVE1 fixed (pool hang). e2e iteration_85/86 PASS |
| 12.0.1 | phase-release-12.0.1 → 5ff53fc | OABK-I1: POST /books idempotent (key required, 428 without), GET /books (this phone's list), Content-Disposition exposed |
| 12.0.2 | phase-release-12.0.2 → c3fd354 | PAY2: the payment future-date rule runs for every allocation mode (the app found a 2099 payment accepted) |
| 12.0.3 | phase-release-12.0.3 → f8b0fa2 | PRS1: the Present cost sheet quotes the wizard's 3j-v2 price (was ₹4,14,590 low for C-1402); legacy flats = the wizard's legacy breakdown; shape unchanged + new optional fields (model, total_*_paise, parts) |
| 12.0.4 | phase-release-12.0.4 → b9a3d76 | BKS1: list order never depends on page size (test-lineage rows last at the DB level; the "-" default sort sign fixed) for bookings, customers, leads, refunds, service-requests |
| 12.1.0 | phase-release-12.1.0 → (see FORK_GUIDE §2) | P14 BKA-LIFE on the owner-app: cancel, agreement signed/correct/read, other-charges demand (L1); waivers + credit note (L2; r1: PIN on cancel and on a self-approved request; the app scopes credit notes to the project); transfer, swap, complete, refunds list, refund pay (L3) + TFX1 (fixture fix). Report: qa/release12/release12_1_0.md |
- The independent app e2e: iteration_87 (7/10) → after AP-FIX1 + 12.0.3 + 12.0.4, **iteration_88 8/8 PASS**.

### In flight (not merged)
- **None.** P14 (bkal1 → bkal2 → bkal2-r1 → bkal3, tags phase-bkal1 … phase-bka-life) and TFX1 are on main as 12.1.0. Next: P15 phase SEC (sec1, sec2, flk1 → 12.2.0).
- Old unmerged refs to keep but never merge: `bw1` / `phase-bw1` (replaced by bw1r), `oabk` / `phase-oabk` (re-applied in R12), `*-merged-attempt1`, `phase-ka*`, `bka3d-cache-wip` (history).

### App (Expo, /app/mobile, on main; built by e1_expo_frontend_dev)
- Accepted pockets, in order:
  - **A-UI5** (Liquid Satin Glass + FLUX Reference 2) and **A-UI5-r1** (tab and sheet frame drops);
  - **AP-W1** (the write client: Idempotency-Key per action, PIN sheet + stamp, retries, plain-English errors; the Downloads screen) and **AP-W1-r1** (expo-file-system + expo-sharing for native open/share; hand-written error texts) and **AP-W1-r2** (book resend by key; this phone's list);
  - **AP-PR** (Sales grid → flat card → hold/release/undo; Present mode, exit by the app PIN);
  - **AP-BK** (the booking wizard: Who → Price & Plan → Confirm) and **AP-BK-r1** (expo-image-picker KYC; contrast; narrow + reduce-motion);
  - **AP-BL** (bookings list + detail; drill rows → booking) and **AP-BL-r1** (P5: show exactly what the routes return — ruling B);
  - **AP-PY** (record payment, cheques in hand: clear/bounce/reverse);
  - **AP-DOC** (documents, "Send to customer" share link, expired/too-large handling, store variant title);
  - **AP-FIX1** (the wizard follows the website's is3j rule: cost-ready → the 3j-v2 price, legacy → breakdown-preview; second-Prepare message; 3 small wizard fixes).
- Proof for each is in `/app/mobile/qa/<pocket>/`.
- **Known small open item:** the Confirm "Flat" line is empty when the wizard is opened by a direct link rather than from the grid. It goes into P29.
- The app identity is fixed (never change it):
  - private: name **Hindu**, package **in.bharat.hindu**, a gold ॐ on deep maroon #500718, no "KKT" before the PIN;
  - store: **KKT Owner / com.kkt.owner** (`EXPO_PUBLIC_APP_VARIANT=store`);
  - `EXPO_PUBLIC_BACKEND_URL` for builds = https://billpe.com; versionCode 1.
- **APK:** the owner was told to build a TEST APK for phone-only checks (screenshot block, recent-apps cover, native open/share, camera, real speed), and that the app talks to LIVE data, so **no booking or payment from the app yet**. Whether he has built it is unknown. Ask nothing; take his phone results when he sends them.
  - New native modules were added (file-system, sharing, image-picker), so any older APK lacks them.
  - When he builds again over an installed APK, the versionCode must go up (bump it in the app pocket that precedes the build).

## 4. The plan from here (MASTER_PLAN "REVISION 2026-12-15", updated)
**ERP track (web_app_dev):**
1. **P14, BKA-LIFE** (phaseBKALIFE docs):
   - L1 `bkal1`: finish its gate → tag phase-bkal1 → backup;
   - L2 `bkal2`: waivers;
   - L3 `bkal3`: transfer, swap, complete, refunds + the phase totals (Q-1575 on the 3-arm meter) → tag phase-bka-life.
   - Each pocket is tagged and backed up.
   - Then **release 12.1.0**: a --no-ff merge that keeps the mobile commits, a full suite, merge_check, the tag, a backup.
2. **P15:** owner-app write security + **WPF2b** (the rest of the scope backlog) + **FLK1** (the flaky tests: test_connection_matrix data-dependence, test_a3_status flat race, the "Event loop is closed" xdist pairing). Write its phase docs at kick-off.
3. **P16:** capacity S1 (10,000 staff, heavy Powerful compute, grid cache, write bursts, the LANE1 Plan of 1.5 ms, **METER1**: a quieter speed meter) + RB1 if a no-transaction path can reach live.
4. **R12b:** integration + the heavy gate + the e2e → the owner deploys.

**App track (e1_expo_frontend_dev):** waits for 12.1.0, then:
- **P28:** lifecycle actions in the app (cancel, agreement, other charges, waivers, transfer, swap, complete, refunds) through the write client, offered only when `/actions` allows them;
- **P29:** app-wide quality + the final app e2e + the owner's phone checklist (include the Confirm flat-line fix);
- **P30:** the HANDOFF guide + test APK;
- **P31:** the final private APK + the store AAB.

**After both tracks:** the KKT customer marketing website (parked), then the startup/SaaS edition (one codebase with an edition config; confirm deployment mechanics with support first).

**Deploy windows for the owner:** any time now ships 12.0.4. After 12.1.0 it ships the lifecycle API. After R12b it ships everything.

## 5. How work is run (keep exactly this)
- **E3 (orchestrator)** writes the phase docs (`/app/memory/product/phase<NAME>/requirement.md` + `journeys.md`, in the e4-product-spec format) **and commits them on main by pathspec before briefing.** The Expo agent only sees committed docs.
- **web_app_dev** (background): server/website pockets, each on its own branch + worktree from the right base. The pocket ends with labs on fresh copies, one full suite (the standard sharded wrapper), a report in `memory/qa/<pocket>/`, a tag, and an off-box backup with the OB2 tool + a restore-check.
  - App-blocking and security/money fixes are tiny pockets from main, released as **12.0.x**: a --no-ff merge keeping the mobile commits, merge_check `FRONTEND == HEAD`, the tag, a backup.
- **e1_expo_frontend_dev** (synchronous call): app pockets in /app/mobile only.
  - Commits are small, pathspec /app/mobile only, with a secret scan, and the app must run after every commit.
  - No server change, English only, no new native module without the orchestrator's approval, identity untouched.
  - Test data rules: no KKT writes except the recorded fixtures; use the 422-invalid-body method (a body the schema rejects before the handler) or website refusals; **never send crafted out-of-range values to real data** (the 2099 incident).
- **e2e_tester:** after big releases and app pocket groups, with ≤ 8 acceptance rows, seed facts and declared deviations. Reports are in `/app/e1_test_reports/iteration_N.json`: iteration_85–86 R12a; 87–88 the app track.
- Must vs Plan: a Must fails → stop and fix inside the pocket (or report). A Plan misses → report the numbers and continue.
- Speed Musts use the **3-arm meter** (browse-only, website control, app; 3 trials; spreads reported): app ≤ control + 5 points. The absolute "≤ 15 %" was dropped because the meter's own browse load is about +14–16 %.

## 6. Key rulings already made (don't re-litigate)
- **P5, ruling B:** booking/payment screens show P5/cash to people whose route rights allow those routes (the server decides). Company-wide P5 reports/books need the P5 right. Customer **Present mode never shows P5.** The app shows exactly what each route returns, with no client-side P5 gating.
- **The PIN stamp** (≤ 120 s, one per attempt that reaches the handler) is required for money/dues/ownership/status writes: booking create, payments + cheque clear/bounce/reverse, cancel, agreement signed/correct, other-charges demand, waiver approve, transfer, swap, complete, refund pay. **No PIN** for: book prepare, the document share link, waiver request/reject/cancel, hold/release (as the server defines).
- **Owner-app idempotency:** company + link + key, 24 h; store 2xx + deterministic 4xx only.
- **The BKA3d answer cache was dropped.** A global write-version doc touched every website write. LANE1 (one DB round trip for the lane checks; the rate-limit count at w:1, an accepted failover caveat) fixed the speed instead. The cache history is tag `bka3d-cache-wip`.
- **PDFs and books render in the BW1 pool** (data step on the loop, pure render in the worker, run_ctx). PDFs are byte-equal to before.
- **Present exit needs the app PIN**; the Present cost sheet = the wizard's price (PRS1).
- **The wizard follows the website's is3j rule** (cost-ready → 3j-v2 price; legacy → breakdown-preview).
- **Fixtures** live in KKT preview only, made through the website APIs by idempotent tools:
  - "ZZ App Test 1/2/3" bookings, all cancelled now;
  - the "ZZ App Sales NoP5" role = a copy of KKT "Sales" minus P5, plus ownerapp.phone.link;
  - TS7202/TS7101 R12 e2e fixtures.
  They are kept out of golden counts (see FORK_GUIDE).

## 7. Backups and what a fork can lose
- **Platform "Save to GitHub" saves main only.** Every branch and tag is in the **off-box bundle** (a private Supabase bucket, `kkt-devbackup:preview/devbackup/`, keep-1 by design, complete stamps only, the OB2 tool).
  - **Pre-fork backup done 2026-12-16 11:05 UTC:** stamp **20261216T110506Z**, ref_count **166**, newest_tag phase-release-12.0.4. It includes main 81dbceb and bkal1 f7027f0. The restore-check showed sha_bad [], refs_missing [], 0 local refs changed. Any later backup replaces it (keep-1).
  - Restore after a fork: `cd /app/backend && python -m tools.offbox_backup restore-check` (it reads the newest complete stamp), then restore the refs as in FORK_GUIDE §D.
  - **Not yet in the off-box store:** `test_credentials.md` and the /root lab scripts. The builder was stuck at the fork moment. If the fork loses them, see §0 step 4.
- Gitignored or outside-git items that a fork may lose:
  - `/app/memory/test_credentials.md` (logins and PINs; include it in the off-box forkpack);
  - `/root/*.sh` and `/root/ka/tools/*` (lab runners; their canonical copies should be in the repo or the forkpack);
  - `/root/design_refs/` (the owner's private design references; re-fetch them by artifact id with get_assets_tool: the FLUX video `d16f8acc-8f35-4782-aacc-1fd1f62a64ea`, plus the toggle screenshots of 2026-12-13/14; never put them in /app);
  - worktrees under `/root/*wt` (uncommitted work only; their commits live in /app/.git).

## 8. Backlog (open, ranked)
1. **TIE1:** the 2 FAIL rows in the Universal tie-out (the activity live-log tie), identical on R11 and R12. Bounded check: lab artefact or real bug.
2. **WPF2b:** the remaining scope candidates (FORK_GUIDE §8, the WPF2 list); company-wide loans and cash opening/contra undo stay without a project by design.
3. **FLK1:** the three flaky tests above (never skip them).
4. **RB1:** a no-transaction create leaves the flat version +1 and re-stamps status_changed (preview only; live has transactions).
5. **RO1:** a PRJ-1 Excel row-order change, seen after a PDF on one copy and reproduced against R11 in the R12 gate. Mechanism unknown; a guard test exists.
6. **METER1:** a quieter speed meter (P16).
7. **S1 capacity:** heavy Powerful report compute, the grid cache (BKA1b Plan missed: +13.25 %), write bursts, 10,000 staff.
8. **IDEM1:** the website's generic idempotency middleware keys by IP and stores retryable errors (owner-app paths are already exempt).
9. App: the Confirm flat line empty on a direct link (P29).
10. **TIE2 (added 2026-12-16, from the L1 gate):** the website's FIN-2 "X brought the most" sentence picks by row order when two payment modes tie on share. The same-code control showed the same 6 FIN differences, so it is not caused by L1. A website fix in its own pocket, after P15.
11. **TFX1 (added 2026-12-16):** `test_phase_s2_api::TestAgreementSigned::test_mark_whatsapp_then_restore`'s fixture picks a `p5_first` booking and gets 422 (WB-L1a). It fails on main too. Test-only pocket from main, merged at 12.1.0. Being done before L2.
12. **SitePe:** a separate product and project. It waits for the owner's `SITEPE_CLIENT_KEY` through the secure card. Its website preview (`kkt-construction-erp--0j3lwram`) had /api 404; the owner was told to wake or refresh it in that project.

## 9. Secrets
- Check with `secrets_list`; ask only through `secrets_request`; never in chat, never in git, never print them.
- Stripe test and Resend are Emergent-managed; never ask for them.
