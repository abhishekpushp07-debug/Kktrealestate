# ⭐ FORK START HERE: BillPe / KKT Constructions (rewritten 2026-12-18 ~14:30 UTC, before fork #6)

> The FIRST file to read after a fork. Short on history, complete on state. Deep detail: **FORK_GUIDE.md** (operations, traps §8, architecture §7), **MASTER_PLAN.md** ("REVISION 2026-12-16" at the top is binding), **overview.md** (features F-1…F-138), each `phase*/requirement.md` + `journeys.md`, and the release notes in `memory/qa/release12/`.
> If anything here disagrees with older sections of FORK_GUIDE, **this file wins.**

---

## 0. The first 60 minutes after the fork (in order; read-only until step 4)

### Step 1: read
This file top to bottom, then FORK_GUIDE §1 (the owner), §2 (environments), §7 (architecture), §8 (traps), §D (rules for every pocket + the OB2 off-box tool), then `golden_rules.md` and `/app/AGENTS.md`.

### Step 2: check the state (change nothing yet)
| Check | Expected before the fork (2026-12-18) |
|---|---|
| `cd /app && git log --oneline -3` | main = **f667bb6e** ("Auto-generated changes", a platform commit of tester files) on top of **7bc905e5** (release 12.2.1), or a later docs/release commit (e.g. 12.2.2 if MEM1 landed) |
| `git tag -l 'phase-release-12*'` | 12, 12.0.1 … 12.0.4, 12.1.0, 12.1.1, 12.1.2, 12.2.0, 12.2.1 (+ 12.2.2?) |
| `git for-each-ref \| wc -l` | about 205 refs (83 branches + tags) |
| `curl localhost:8001/api/health` | version 12.2.1 (or 12.2.2) |
| web preview / Expo preview / `/api/openapi.json` | 200 / 200 / 200 (Expo is 502 after a restart: step 4) |
| `df -h /app` | ≥ 2 GB free (/app, /root and /data/db share ONE ~9.8 GB device) |

### Step 3: if git came back as ONE "post fork init" commit (it did on forks #4 and #5)
Work is NOT lost. **Use the GR4 method** (phaseGR4/requirement.md; it worked perfectly on fork #5):
1. Wait until no `git gc` is running and there is no `/app/.git/index.lock`.
2. Find the newest copy of all refs:
   - **local:** `/root/gr/kkt_branches.bundle` (`git bundle list-heads` it);
   - **off-box:** `cd /app/backend && python -m tools.offbox_backup restore-check` (newest complete stamp).
   - Use whichever is newer. They should match the pre-fork stamp named in §7.
3. Prove the fork's tree has no app-code change versus the bundle's main. In a scratch bare clone: `git diff <bundle main> <fork commit>`. Expect only memory/, test reports, tester files and the host rewrite.
4. Fetch every bundle ref into /app at its exact SHA, skipping `refs/heads/main` and `worktrees/*`.
5. On main (the fork commit), run `git merge -s ours --no-ff --allow-unrelated-histories <bundle main>`.
   - The tree stays the same (`git diff <fork commit> main` must be empty).
   - Main stays a fast-forward of the platform's commit, and every old tag becomes reachable again.
   - Tag it `phase-gr5`.
6. Compare `for-each-ref` with the bundle's list-heads: 0 missing, 0 at another SHA.
7. Rebuild any worktree whose `.git` pointer is dead (never run git inside it). First save its uncommitted files by diffing it against `git archive <branch>`.
8. Run the OB2 upload + restore-check.
- Give this to **web_app_dev** as a pocket with requirement + journeys docs, exactly like phaseGR4.

### Step 4: environment after the fork (builder task, with my brief)
- `bash /app/backend/tools/merge_check.sh`: it brings Expo back and checks SERVED == FRESH and FRONTEND == HEAD.
- **ERP_PUBLIC_URL (critical, learned on fork #5):** the preview host changes with every fork.
  - The backend's Supabase storage self-check calls `{ERP_PUBLIC_URL}/api/health/host-proof`. If that points at the old host, storage turns OFF on preview: every `sb:` object (photos, KYC, documents) answers 503.
  - Fix: open the secure key card (`secrets_request`) for **ERP_PUBLIC_URL**, backend, **test slot** = the NEW preview URL; the owner saves it. Then restart the backend once and re-run `pph1_probe.py`.
  - Never touch the live slot unless the owner says it is wrong.
- Restart the memory logger: `/root/memwatch.sh` (every 10 s, appending to `/root/memwatch.log`).
- `/app/memory/test_credentials.md` is gitignored. It survived fork #5 (the working tree is copied), but check it.
  - If it is missing: re-run the idempotent fixture tools (`backend/tools/r12_e2e_fixture.py`, `backend/tools/app_track_fixture.py`) and rebuild the file from their output.
  - Never put passwords in git.
- If /root was lost (never happened yet): the lab runners' text copies are in `memory/forkpack/root/`, if the pre-fork pocket FK6 landed (§7).

### Step 5: tell the owner and continue
3–4 short lines in Hinglish, then **continue the plan (§4) without asking.**

---

## 1. The owner and his rules (non-negotiable)
- **Who he is:** the owner of KKT Constructions. Non-technical.
- **How to write to him:** simple Hinglish (Roman Hindi + English), short, no jargon. He says: "Don't stop, don't rush, you are my CTO, take all decisions, don't ask me. Build at PUBG parameters, in small and perfect pockets."
- **Never stop to ask** about things you can decide. Only these go to him: deploy (Publish → Web only), Save to GitHub, an APK build, checks on his phone, and keys through the secure card.
- **Golden rules:**
  - quality first; cost matters, but never above quality;
  - small isolated pockets (one never disturbs another);
  - **Republish, never Replace**;
  - never invent requirements;
  - never weaken security or tests to get green;
  - evidence before every claim;
  - be very sensitive to what is already built.
- **Diamond rules:**
  - reuse the website's own handlers (never re-implement money rules);
  - prove app = website with twins;
  - P5 ruling B (§6);
  - KKT preview data is read-only in tests (except recorded fixtures);
  - never put a secret in chat or in git.
- **Order (owner, 2026-12-16; binding): KKT first, then launch.**
  - Track 1, KKT: the ERP + the Hindu app (private APK) + R12b-K + the deploy, then the KKT customer website "The Elite" (no owner content yet: build from ERP/CMS data with tasteful empty states, invent nothing).
  - Track 2, launch: P16 capacity (10,000 staff) + the Play Store app + the Startup/SaaS edition.

## 2. Environments
- **Preview:**
  - before fork #6: web `https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com`, Expo `https://kkt-realty--40ju7ct1.expo.preview.emergentagent.com`, env_slug `kkt-realty--40ju7ct1`;
  - **after a fork, get the new URLs with get_preview_url** and fix ERP_PUBLIC_URL (§0 step 4).
- **Fork #6 (2026-12-18 20:26 UTC):** web `https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com`, Expo `https://kkt-erp-fork--2bt8g00f.expo.preview.emergentagent.com`, env_slug `kkt-erp-fork--2bt8g00f`. Git was re-initialised again; GR5 restored it (phase-gr5 = 193ebf49, 206 refs, mem1 rebuilt = b4cbff28, stamp 20261218T204053Z). ERP_PUBLIC_URL test slot saved 20:34:11 UTC; the owner's value carries a trailing "/login" path (he declined to re-save; storage still verified, because the self-check uses host only; the link builders are hardened in URL1).
- **Production: https://billpe.com** (agents can't reach its DB; only the owner deploys).
  - **12.2.12 (REF1: one refund rule, services/refund_rule.py, used by Universal / owner app / classic Cancellations / CUS-2 / CUS-5 / FIN refunds owed; CAP1: no silent caps, outstanding says "Showing N of M") merged to main 2026-12-22 (7076d0ac), tags phase-ref1, phase-release-12.2.12; preview serves it; live = 12.2.10 until the owner publishes** (record: memory/qa/release12/release12_2_12.md; owner note: owner_deploy_12_2_12.md). Next: LR1 (launch reset).
  - **12.2.11 (ORD5: the remaining list engines end in a total order (24 order-only routes + tower-template label); Home "Overdue" = top 8 chosen in a sorted DB read (balance desc, due asc, bill no.), membership changes only on exact ties) merged to main 2026-12-22 (4bcf7109), tags phase-ord5, phase-release-12.2.11; preview serves it; live = 12.2.10 (owner published 2026-12-21 23:13 UTC)** (record: memory/qa/release12/release12_2_11.md; owner note: owner_deploy_12_2_11.md). PSPL1 CLOSED, owner-decided: keep as is (90+). Next: REF1 (Universal "Refunds owed" split-refund rule), then launch reset (LR1).
  - **12.2.10 (ORD4: FIN-5 Billed rows in allocation.history_key order, so same-due bill labels follow the ledger; CUS-1 first booking by booking number; FIN-5 vs ledger law row; read-order probe: no FIN/CUS engine left depending on read order) merged to main 2026-12-21 (89c3c156), tags phase-ord4, phase-release-12.2.10; preview serves it** (record: memory/qa/release12/release12_2_10.md; owner note: owner_deploy_12_2_10.md). Open: PSPL1 (owner).
  - **12.2.9 (ORD2: allocation.history_key (posted, bill no.) for the ledger status FIFO + FIN-3, receipt_key (due, posted, bill no.) for new receipts; FIN-3 == ledger law with 16 named exceptions; ledger.fifo_realign audit) merged to main 2026-12-21 (f959e76c), tags phase-ord2, phase-release-12.2.9; preview serves it** (record: memory/qa/release12/release12_2_9.md; owner note: owner_deploy_12_2_9.md). Open: PSPL1 (owner, ₹1,11,422 band placement); FIN-5 Billed labels same-due bills in read order.
  - **12.2.8 (ORD3: B.uid final tie-breaker on FIN-1 / FIN-3 / FIN-5 / CUS-1 / CUS-2 / CUS-5 detail rows and xlsx Data; FIN-3 output order only, 0 value diffs; 3-boot twin 0/0/0) merged to main 2026-12-21 (80f24f23), tags phase-ord3, phase-release-12.2.8; preview serves it** (record: memory/qa/release12/release12_2_8.md; owner note: owner_deploy_12_2_8.md). ORD2 stays PARKED for the owner; next: ORD2b read-only measurement (memory/qa/phaseORD2/ord2b_report.md).

  - **12.2.7 (ORD1 stable tie order on output lists: drills, FIN-2 lists / xlsx Data; LOGN1 quiet cached-future errors) merged to main 2026-12-21, tags phase-ord, phase-logn1, phase-release-12.2.7; preview serves it; live = whatever the owner last Published** (record: memory/qa/release12/release12_2_7.md; owner note: owner_deploy_12_2_7.md). Backlog: ORD2 (FIN-3 allocation among equal-due bills follows read order). Gate: `test_ci_build` runs alone (its yarn build + the suite's lab servers exceed the 6.0 GB guard); /var/lib/kkt_lab is wiped on a pod restart (keep evidence in /root).
  - **12.2.6 (TIE1 tie-out EL2 law, TIE2 FIN-2 tie winner, LG2 collapsed-rail mark, TT1 signed-out theme, BADF1 owner-app CASH-DAY lone date) merged to main 2026-12-21, tags phase-tie, phase-badf1, phase-release-12.2.6; preview serves it; live = whatever the owner last Published (12.2.4, or 12.2.5 if published)** (record: memory/qa/release12/release12_2_6.md; owner note: owner_deploy_12_2_6.md; nothing to do by hand). Backlog: LOGN1 ("Future exception was never retrieved" log noise). Gate worktrees + lab data live on /var/lib/kkt_lab only (the /app disk is 9.8 GB, shared with /root).
  - **12.2.5 (DEP security + LOGO1) merged to main 2026-12-21, tag phase-release-12.2.5; preview serves it; live still 12.2.4 until the owner Publishes** (record: memory/qa/release12/release12_2_5.md; owner note: owner_deploy_12_2_5.md incl. the one-time PDF-logo upload at /masters/company). Open: FLK-S1 (diagnostic plugin `backend/tools/lab/flake_diag.py` goes into every sa + rs suite: `PYTHONPATH=backend/tools/lab PYARGS="-p flake_diag"`). Next pockets: independent e2e on preview + Expo AP-UI7 (mobile/ only) by the orchestrator; then TIE1.
  - **Live runs 12.2.4 since 2026-12-20 07:18:29 UTC** (owner Publish from this fork; health ok, transactions on, startup done, / and /login 200, /api/public/* 404, /link answers the 12.2.4 schema). Next: the owner builds APK v3 (versionCode 3) and runs the phone checklist.
  - **Live ran 12.2.2 from 2026-12-19 17:03:41 UTC, then 12.2.3 from 19:06.** The owner used "Replace Published Website" FROM THIS FORK (kkt-erp-fork--2bt8g00f), keeping the existing DB, so **this fork now owns the billpe.com deployment**. Any Publish from this job ships /app main.
  - Before that: live ran 12.2.1 (seen 2026-12-18 ~20:50 UTC: started 20:22, multi-document-transaction, transactions_supported true, startup done, / and /login 200). So the 12.0.2 → 12.2.1 jump already happened on live; R12b-K is re-scoped (phaseR12bK/requirement.md header).
  - Earlier: 12.0.2 from 2026-12-16 ~06:00 UTC.
- **Preview Mongo is standalone** (no transactions; "ordered-writes+compensation"); **live has multi-document transactions.** LED1/ACC1/LOAN1/CNT1 are fully atomic on live; LED1's rebuild gap is a declared preview-only limit.
- **Container restarts are FREQUENT** (2026-12-17: 11:12, 12:34; 2026-12-18: ~07:09, ~10:19?, 13:53).
  - They wipe `/tmp` and `/var/lib/kkt_lab` (the overlay), stop Expo (502) and can kill a running agent.
  - `/app`, `/root`, `/data/db` and the off-box store survive.
  - Every long job must be restart-safe per shard/chunk, with outputs copied to /root as they finish.
- **Memory limit: 8 GiB per container** (cgroup).
  - The suite's frontend build test peaks at ~2 GB and the preview mongod holds ~1.1–1.6 GB.
  - Rules: ONE heavy job at a time; ≤ 2 private mongods with `--wiredTigerCacheSizeGB 0.5`; the shards.sh pre-shard guard (memory.current − inactive_file > 6.5 GiB → wait ≤ 10 min), the stale-test-server kill on 8091 and a fresh fake_supabase stay on.
- **Disk:** /app + /root + /data/db share ONE ~9.8 GB device.
  - Keep ≥ 2 GB free (the books answer 507 DISK_LOW below that).
  - Heavy scratch (mongo copies, dumps, private dbpaths, PDF/Excel outputs) goes on `/var/lib/kkt_lab` (overlay, ~29 GB, NOT durable).
  - ≤ 2 worktrees in /root, each removed once its pocket is tagged.
  - Never touch the preview mongod's settings.
  - Never drop test_database / kkt_test / kkt_oa2_src (the suite's snapshot source) / kkt_volume / kkt_r5_src / kkt_r3ab_r2 / kkt_cx_src.
- **The platform's own outages kill the builder** (2026-12-18 ~07:05: a post-hook "psycopg2 connection refused", HTTP 500). It isn't our code: re-dispatch the builder with a full brief.
- **The builder can get STUCK** (2026-12-18 after 13:53). get_agent_status says "stopped, no result", but a new dispatch errors with "instance name web_app_dev is held by a live instance", and cancel_subagent didn't free it. Support: no user-side fix; email support@emergent.sh with the job id. A fork gives a new job.

## 3. Where things stand (2026-12-18 ~14:30 UTC)
### Server releases on main
Each was gated: full suite + merge_check FRONTEND == HEAD + an OB2 backup; the big ones also had the independent e2e.

| Release | Tag → commit | What (plain) |
|---|---|---|
| 12.0.0–12.0.4 | phase-release-12 … 12.0.4 (a6789d9 … b9a3d76) | R12a chain; OABK-I1 books idempotent; PAY2 future-date rule; PRS1 Present price = wizard price; BKS1 list order. **Live = 12.0.2** |
| 12.1.0 | phase-release-12.1.0 → d9faa7ec | **P14 BKA-LIFE**, the owner-app lifecycle: cancel, agreement signed/correct, other-charges demand (L1); waivers + credit note (L2, r1: PIN on cancel and on a self-approved request; the app's credit-note PDF is project-scoped); transfer, swap, complete, refunds list + pay (L3); TFX1. e2e iteration_89 10/10 |
| 12.1.1 | phase-release-12.1.1 → 16f0e653 | AT2: `/me.rights` + the `--p28` fixture (ZZ App Test 4–7) |
| 12.1.2 | phase-release-12.1.2 → 33d9b8a3 | **TRF1** (the booking's flat label follows the flat after a transfer/swap), **AGR1** (`/actions` gives p5_first bookings the "Agreement desk" reason), **AT3** (`/me.user_id`) |
| 12.2.0 | phase-release-12.2.0 → c2d7c225 | **P15 security:**<br>• **SEC1**: 11 website scope gaps → 404;<br>• **SEC2**: the owner-app attack matrix, 40 routes, 637 probes, 0 failed, 37 valid controls;<br>• **TRF1R**: a migration repairing stale labels, 6 on preview;<br>• **LED1**: the ledger rebuild is atomic (807 → 0 empty reads on rs);<br>• **ACC1**: the access save never wrong-allows (18 → 0, both modes);<br>• **UPL1**: the app's KYC part cap is 5 MB (photos over 2 MB used to fail);<br>• **FLK1**: 4 flaky tests root-fixed;<br>• PPH1: storage back after the ERP_PUBLIC_URL fix.<br>e2e iteration_91 10/10 |
| 12.2.1 | phase-release-12.2.1 → 7bc905e5 | **CNT1** (block unit_counts never drift: the delta comes from the write's own pre-image; main drifted 64/67 → 0/1,000; the migration `cnt1_unit_counts` repairs drifted blocks, 1 on preview) + **LOAN1** (the loan-schedule regenerate never shows an empty schedule: 173/105 → 0) |

- **One-time steps are watermarked per (step, VERSION).** EVERY one-time step re-runs once at each version bump, so all of them must be idempotent. **At live's first start (12.0.2 → 12.2.x), `trf1r_flat_display` and `cnt1_unit_counts` run for the first time**, logging counts only.

### In flight at the fork moment
- **MEM1** (test-only): branch `mem1` = 8c1a18c6, worktree /root/mem1wt.
  - The CI build test strips inherited build settings so build.js applies its OWN defaults, exactly as the deploy does, and asserts them.
  - **build.js is NOT changed; the heap stays 2048** (ruling: build.js is what the live deploy runs, and the bundle will grow).
  - Still to do: the test alone 3× under the harness, ONE full sa suite, then **release 12.2.2**.
  - The run was cut by the 13:53 restart, and the builder instance stopped without a result.
- Old unmerged refs to keep but never merge: `bw1`, `oabk`, `*-merged-attempt1`, `phase-ka*`, `bka3d-cache-wip`, `cand1220`, `cand1221` (gate candidates, already merged).

### App (Expo, /app/mobile, on main; built by e1_expo_frontend_dev)
- **Accepted pockets:**
  - A-UI5(+r1), AP-W1(+r1, r2), AP-PR, AP-BK(+r1), AP-BL(+r1), AP-PY, AP-DOC, AP-FIX1;
  - **AP-LC (P28, lifecycle actions; phase-aplc)**;
  - **AP-Q (P29)**: phase-aplc-r1 (Approve greyed on your own waiver; AGR1/TRF1 verified), phase-apq1 (0 × 429 on normal use; was 5–11 per load), phase-apq2 (the Confirm "Flat" line), phase-apq3 (21 screens × 3 widths = 0 issues; 64 forced states; 0 console errors in 10 min; frames ≤ 0.53 %), phase-apq (**/app/mobile/qa/PHONE_CHECKLIST.md** for the owner).
  - Proof is in `/app/mobile/qa/<pocket>/`. e2e: iteration_90 (P28) 15/15.
- **Declared:** JRN-1103 (agreement signed → correct from the app) rests on the server's L1 twins. Every ZZ booking is p5_first, and flipping a project's billing rule for a test was refused.
- **Identity (never change):**
  - private: **Hindu**, **in.bharat.hindu**, a gold ॐ on deep maroon #500718, no "KKT" before the PIN;
  - store: **KKT Owner / com.kkt.owner** (`EXPO_PUBLIC_APP_VARIANT=store`);
  - `EXPO_PUBLIC_BACKEND_URL` for builds = https://billpe.com.
  - **versionCode = 1.** Whether the owner ever installed a test APK is unknown, so **bump versionCode before the next build** (P30).
- **APK rule:** the app talks to LIVE data. Until R12b-K + the deploy, **no booking or payment from the app.** A test APK is only safe AFTER the owner deploys 12.2.x (otherwise the app expects routes live doesn't have).

### Test fixtures on KKT preview (recorded in test_credentials.md)
- ZZ App Test 1–3: cancelled.
- **ZZ App Test 4–7** = BK-2627-3378…3381 (Tower C, Shree Ganesh Heights). They carry the P28 real writes:
  - 4: cancelled + refund RF-2627-1005 paid;
  - 5: waivers WV-0106 Cancelled, WV-0107 Approved (CN-0072), WV-0108 Rejected;
  - 6/7: transfer + swap; now C-1103 / C-1202.
- **`app_track_fixture.py --p28-cleanup` has NOT been run yet.** Run it (via the builder) AFTER the final app e2e (P29's AP-Q4 part 2, see §4).
- The "ZZ App Sales NoP5" role; the TS7202/TS7101 R12 e2e fixtures.

## 4. The plan from here (Track 1: KKT)
**Server (web_app_dev):**
1. **MEM1 → release 12.2.2** (finish as described in §3).
2. **R12b-K** (phaseR12bK/: REQ-1749…1756, Q-1681…1685, JRN-1119…1127): the final gate before the deploy.
   - Items: the **upgrade path** (12.0.2 data → 12.2.x starts twice; every one-time step listed with its time at KKT size and second-run changes = 0; a non-idempotent step = STOP), the **rollback** check (12.0.2 boots on the upgraded data), money unchanged vs 12.0.2 apart from the declared changes, 2 sa + 2 rs + 1 shuffled full runs, isolation + P5, speed vs 12.0.2, a KKT-scale load, boot, scans, the EL lab with writes, the merge_check matrix ×3, and the **owner deploy note**.
   - Then the owner deploys; JRN-1127 (the post-deploy health check) is the orchestrator's.
3. After the deploy: the orchestrator runs `--p28-cleanup` via the builder (after the final app e2e).

**App (e1_expo_frontend_dev):**
- **AP-Q4 part 2:** the orchestrator runs e2e_tester over every app pocket (mobile), after 12.2.x is on preview (it already is).
- **P30:** the HANDOFF guide + a test APK, after the owner deploys 12.2.x. Bump versionCode first.
  - **P30 DONE (2026-12-19):** commit 221a7ab6, tag phase-p30; versionCode 2 / version 1.0.1; Settings shows a read-only "Server" line; guides in /app/mobile/qa/APK_INSTALL_GUIDE.md + PHONE_CHECKLIST.md (live-data warning).
  - Owner steps: Publish (deploys 12.2.2), then Publish → Manage Publishing → Get builds → Android builds → Generate new build (package in.bharat.hindu: it locks at the first build).
  - OPEN: which EXPO_PUBLIC_BACKEND_URL the Android build bakes in. It is a system key, shared, no slots; support could not confirm. Gate: on the phone, Settings → Server must show billpe.com (or the deployment's *.emergent.host). If it shows a preview host, fix it through the secrets card (live value), never a hard-coded URL.
- **P31:** the final private APK only. The store AAB moves to the launch track.

**Then:** **CW**, the KKT customer website "The Elite": CW1 look + Home + projects; CW2 flat profiles, media, walkthroughs, brochure, enquiry → Leads; CW3 SEO, speed, own domain.

**Then Track 2 (launch):** P16 capacity, the Play Store app, the Startup/SaaS edition (WPF2's 623-load company-filter sweep is mandatory before outsiders; review whether customer create/edit should follow project scope).

## 5. How work is run (keep exactly this)
- **E3 (orchestrator):**
  - writes the phase docs (`phase<NAME>/requirement.md` + `journeys.md`, e4-product-spec format) and the F-row in overview.md;
  - has the **builder commit them on main by pathspec** before the app agent is briefed (the app agent only sees committed docs);
  - checks every builder claim itself (git, curl, reports) before accepting.
- **web_app_dev** (background, instance name `web_app_dev`):
  - server/website pockets, each on its own branch + worktree;
  - labs on FRESH copies (never preview test_database);
  - ONE full suite (the standard 4 shards × 1 worker, sa and rs where it matters);
  - a report in `memory/qa/…`, a tag, the OB2 upload + restore-check;
  - releases are --no-ff merges into main + version + openapi + owner_app_docs --check + merge_check + a note + a tag + OB2.
  - **If it stops/fails** (restart or platform outage): `get_agent_status`; if it says "stopped, no result", `cancel_subagent web_app_dev`, then re-dispatch with a FULL brief (state + tasks + standing rules). The new instance has no memory.
- **e1_expo_frontend_dev** (a synchronous call):
  - /app/mobile only; commits by pathspec mobile/ only, with a secret scan;
  - no server change, English only, no new native module without approval, identity untouched;
  - test data: no KKT writes except recorded fixtures; the 422-invalid-body method or website refusals; never crafted out-of-range values on real data.
- **e2e_tester:**
  - after big releases and app pocket groups; ≤ 8 acceptance rows, seed facts and declared deviations;
  - KKT is read-only for it (phone links: link → approve → revoke);
  - reports: `/app/e1_test_reports/iteration_N.json`, latest 89 (12.1.0), 90 (P28), 91 (12.2.0).
- **Tests run ONLY through the harness** (shards.sh / multi_test with a private mongod). A plain pytest with /app's .env once overwrote kkt_test.
- **Must vs Plan:** a Must fails → stop and fix inside the pocket (or report); a Plan misses → report the numbers and continue.
- **Speed Musts:** the 3-arm meter, app ≤ control + 5 points.
- **Flaky tests are root-caused**, never retried away. A test that waits for quiet must hit its cap as a FAIL.

## 6. Key rulings already made (don't re-litigate)
- **Booking-level P5 (orchestrator, 2026-12-19, from e2e iteration_92 BUG-APQ-1):** a booking's three totals (Total deal value, Total agreement value, **Total P5 mode**) and its P5/Account split are part of the booking for anyone who can read the booking (sales.booking.view). That is the owner's 3J rule ("every record shows three totals"; the sales person sets the P5 mode / Account split at booking), and the website does the same. The P5 right `reports.cash_vs_account.view` gates the REPORTS (P5 vs Account families, Universal book, FIN P5 lines), and those scans pass. The app shows what the route returns (ruling B). Not a leak: declare it to every tester. Changing it is an owner decision, never a test fix.
- **P5 ruling B:** routes decide; the app shows exactly what each route returns; Present mode never shows P5.
- **The PIN stamp** (≤ 120 s, one per attempt that reaches the handler; an out-of-scope attempt also spends it):
  - booking create, payments + cheque clear/bounce/reverse, cancel, agreement signed/correct, other-charges demand, transfer, swap, complete, refund pay, waiver approve, **waiver cancel (always)**, **a waiver request when the website self-approves it (`_is_owner`)**.
  - No PIN: waiver reject, a non-owner waiver request, book prepare, the share link, hold/release.
- **Agreement revisions** come from the booking read's `agreement_revisions` (there is no separate route). WB-L1a/WB-L1b are website behaviour, passed through.
- **Customers are company-wide** (website parity): a one-project person may create/edit customers.
- **LED1/LOAN1/ACC1/CNT1:** `uow.unit_of_work()` (joins an open transaction). On standalone, ACC1/LOAN1 use write-new-then-remove ordering; LED1's standalone gap is declared.
- **TRF1R and CNT1 repairs** are versioned one-time steps (they run on live at the next deploy, counts only).
- **MEM1:** never change build.js for test convenience.
- **Never flip a project's rule on preview for a test.**
- **Owner-app idempotency:** company + link + key, 24 h; 2xx + deterministic 4xx only.
- **PDFs/books render in the BW1 pool.** The BKA3d answer cache was dropped (LANE1 instead).
- **Present exit needs the app PIN.** The Present cost sheet = the wizard's price (PRS1). The wizard follows the website's is3j rule.

## 7. Backups and what a fork can lose
- **"Save to GitHub" saves main only.** Every branch + tag is in the **off-box bundle**: a private Supabase bucket `kkt-devbackup:preview/devbackup/`, keep-1, complete stamps only, the OB2 tool. Plus the local `/root/gr/kkt_branches.bundle`.
- **The last stamp before this rewrite: 20261218T085040Z** (after 12.2.1). **A NEW pre-fork stamp must be made right before the fork** (pocket FK6, below), and its id written here:
  - **Pre-fork stamp:** FK6 COULD NOT RUN. The builder instance got stuck after the 13:53 restart, and the platform wouldn't start a new one ("name held by a live instance"). **So the newest backup is stamp 20261218T085040Z** (12.2.1, all refs at that time) + the local `/root/gr/kkt_branches.bundle` (same time).
  - **Refs made AFTER that stamp, which a git wipe would lose:**
    - (a) branch `mem1` = **8c1a18c6** (MEM1, test-only; its files are in `/root/mem1wt`; rebuild the branch from that folder's diff against main 7bc905e5 if git is wiped; the only change is the CI build test + memory/ docs);
    - (b) main's platform auto-commit **f667bb6e** "Auto-generated changes" (tester files e1_tests/*, e1_test_reports/iteration_89–91, memory/mobile/*: all of them are in the fork's working tree anyway).
  - So after a wipe: GR5 restores from 20261218T085040Z / the local bundle; the `merge -s ours` join keeps the fork's tree; then recreate `mem1` from /root/mem1wt (a new commit with the same file content, never a hand edit).
  - **After the fork, do FK6's step 1 (copy /root runners into memory/forkpack/root/) as the first builder chore.**
- **Pocket FK6 (pre-fork, builder; docs + backup only):**
  1. copy the text lab runners from /root into `memory/forkpack/root/`: `/root/*.sh`, `/root/ka/*.sh` + `*.py`, `/root/memwatch.sh`, every `/root/HANDOFF_*.md`. Scan for secrets first; skip any file holding one;
  2. commit this file + the forkpack by pathspec;
  3. OB2 upload (it rebuilds the local bundle) + restore-check;
  4. write the stamp id above, then commit again (docs-only; the stamp still restore-checks clean, because a docs commit after the upload is the 12.2.0 pattern: say "1 commit past the stamp").
- **Outside git (a fork may lose them):**
  - `/app/memory/test_credentials.md` (gitignored; survived fork #5);
  - `/root/*` (survived forks #4 and #5);
  - `/root/design_refs/` (the owner's private design refs: re-fetch by artifact id with get_assets_tool, e.g. the FLUX video `d16f8acc-8f35-4782-aacc-1fd1f62a64ea`; never put them in /app);
  - uncommitted work in worktrees.

## 8. Backlog (open, ranked)
1. **TIE1:** 2 FAIL rows in the Universal tie-out (activity live-log), identical on R11/R12. Lab artefact or real bug?
2. **TIE2:** the FIN-2 "X brought the most" sentence picks by row order (the website's unsorted `$or` plan) on equal shares. A website fix.
3. **WB-L1a/L1b website UX:** the legacy agreement-signed route on p5_first (now reasoned by AGR1); other-charges ALREADY_DEMANDED on v2 lines.
4. **RB1:** a no-transaction create leaves the flat version +1 (preview only).
5. **RO1:** a PRJ-1 Excel row-order change (a guard test exists).
6. **IDEM1:** the website's generic idempotency middleware keys by IP and stores retryable errors (owner-app paths exempt).
7. **Launch track:** WPF2 (the 623-load company filter), S1/P16 capacity + METER1, customers' project scope (SaaS), the Play Store AAB. (Play Store will need the KKT app's OWN privacy-policy + delete-account pages on billpe.com; never SitePe's links. On 2026-12-19 the owner pasted a SitePe website-agent message here by mistake and said to leave it: SitePe is a separate job, nothing from it goes into this repo.)
8. **Other delete-then-insert spots** (listed by LED1, no reader impact found): the start-up backfill rollback, the publish_hold drop.
9. **SitePe:** a separate product; it waits for the owner's `SITEPE_CLIENT_KEY` via the secure card.
10. **AP-UI7 (Hindu app polish): DONE 2026-12-21** — main 9e7aecf0 (tag phase-apui7) + c14323a2 (tag phase-apui7b), 1.0.3 / versionCode 4, report mobile/qa/apui7/report.md, independent e2e iteration_96 10/10 pass. Owner must build APK v4 + phone check. Backlog for app: BAD_FILTER wording "Some filters no longer exist" is misleading for the 92-day date-range refusal (fix with the next phone-check round). Original note: (Hindu app polish, NEXT after 12.2.5 is merged; e1_expo_frontend_dev; new APK versionCode 4; no mobile dependency upgrades):** on 2026-12-20 the owner sent 5 more reference videos (asked "home pr glass and water effect use kiya?"). Copies + frame sheets: `/root/insp_glass/` (v1 "UI/UX Studio 36 interactions" dark micro-interactions; v2 PIN boxes glow + fingerprint ring + date wheel + stepper; v3 Apple light liquid-glass controls; v4 "Quiet Luxury" silk-glass card with big %; v5 "Flux" liquid switch / lens tabs / elastic slider / hold-to-unlock = already in app since AP-UI5/UL). Owner then sent 5 more ("In videos ko bi use krna jab polish phase kro"): w4 = v3 and w5 = v2 at higher resolution (use these for detail), 2 exact duplicates of v4/v5 (deleted), and NEW w3 (45 s, "Liquid Glass" React/WebGL2 kit: a refracting lens slide-to-confirm, a stacking notification centre with Undo/Open, an icon toolbar whose icons expand to say their name, Day/Week/Month/Year tabs over a big figure, glass checkbox, search, "Deployed ✓" button, dark glass dropdown menu). Frame sheets t1–t5, u3/u3b/u4/u5 .jpg in the same folder. Real refraction on Android would need a new native lib (react-native-skia; not in mobile/package.json today) — a CTO decision inside AP-UI7, only with a size/perf proof; otherwise the existing transparency approach. **Owner ruling 2026-12-20: app speed comes first; skipping the new library is fine ("chaho toh chhor do, app speed me koi dikkat na ho"). Default = NO new graphics library; build the look with the existing glass/SVG/reanimated kit.** Home already has glass cards, water orbs, glass rings, liquid switch, lens tab bar, aurora. Known defect: Home Downloads card text cut "Prepare a b…" (numberOfLines in app/home.tsx). Take ideas, not copies; keep calm/reduce-motion; physical-phone smoothness still unverified.
11. **ORD2 (2026-12-21): ORD2b corrected the stop: adopt ONE key K=(due, posted_at, bill no.) → 12.2.9 (0 status/paid_parts/allocation changes; FIN-3 bill rows in 15 bookings now = ledger; totals 0). Still OWNER decision: PSPL1 paid-split BK-2526-3868/3874 (₹1,11,422 aged 90+ although no bill is open: keep, or move to no-bill-line). GST oldest_bill = demands only (kept). Earlier note:** PARKED (money rule, owner must decide): FIN-3 bill-level open/oldest_bill vs ledger disagree in 12 bookings (₹3,28,443) on the preview copy because there is NO single FIFO key: status FIFO `_demand_bucket_open` sorts by posted_at only (batch-posted ties = read order), receipt allocation `open_items` uses (due, posted_at), FIN-3 uses due only. Totals/bands never wrong. Evidence memory/qa/phaseORD2/ (ord2_report, ord2_law_stop, ord2b_report when done). Options in ord2_law_stop.md. Never ship a ledger/allocation/FIN-3 order change without the owner's OK. 12.2.8 = ORD3 only (FIN-1/FIN-5 detail tie-breaker).
12. **OWNER 2026-12-21 (binding): ALL current data (preview AND live) is TEST data; it will be deleted before LAUNCH on 15 Jan 2027.** No more data-specific deep dives; fix RULES only, keep it simple. PSPL1 closed: keep as is (90+). Shipped since: 12.2.9 (ORD2 K2 posted-order status FIFO + FIN-3 = ledger), 12.2.10 (ORD4 FIN-5 labels; CUS-1 order); DEPLOY-JUMP 12.2.4→12.2.10 = SAFE (/root/dj). 12.2.11 (ORD5: 24 order-only + 1 label + dashboard overdue top-8 sorted read) on branch ord5 6c010110, gate partly run, PAUSED for owner publish. NEXT after publish: verify billpe.com 12.2.10; resume 12.2.11; then REF1 = Universal 'Refunds owed' overstates on SPLIT refunds (rule bug, ₹3,10,278 on preview copy; see memory/qa/phaseORD5/ord5_report.md); then launch readiness (go-live data reset scope asked to owner: what to keep / who runs it / Play Store or website needed).

## 9. Secrets
- Check with `secrets_list`; ask only via `secrets_request`; never in chat or git; never print them.
- Stripe test and Resend are Emergent-managed: never ask for them.
- **ERP_PUBLIC_URL test slot** must be updated after every fork (§0 step 4). It was last saved 2026-12-17 07:01 UTC = `https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com`.

## 10. Lessons from fork #5 (2026-12-16 → 12-18)
- The fork wiped git again: GR4 restored it in ~30 min with no file changed (§0 step 3).
- The preview storage silently went off (ERP_PUBLIC_URL). Only the app's Present photo 503 revealed it.
- The disk filled up: /root is on the same device, and 7 worktrees + old bundles had piled up. Now: ≤ 2 worktrees, scratch on the overlay.
- Container restarts at the memory limit + platform restarts: restart-safe runners, memwatch, one heavy job at a time.
- Real bugs found by honest gates, none of them by luck:
  - TRF1 (stale flat labels);
  - LED1 (empty ledger reads);
  - ACC1 (momentary wrong-allows);
  - UPL1 (app KYC over 2 MB failed);
  - CNT1 (count drift, 64/67);
  - LOAN1 (empty schedules);
  - SEC1 (11 scope gaps).
  - Keep the bar.
