# FORK GUIDE: BillPe / KKT Constructions ERP (complete handoff, 2026-12-05 16:30 UTC)

Read this file first, top to bottom. It says where everything is, what is live, what is waiting, what comes next, and every trap already hit. Nothing here replaces the detailed files it points to; it ties them together.

---

## 0. Read these, in this order
1. `/app/memory/product/FORK_GUIDE.md`: this file.
2. `/app/memory/product/golden_rules.md`: the owner's rules. These are law.
3. `/app/memory/product/overview.md`: the confirmed requirements, every feature F-1…F-103 and the phase log.
4. `/app/memory/product/MASTER_GUIDE.md`: the cross-track plan, covering multi-company, the owner app हिंदू (Track B), the emergency lock (EL) and capacity (S1).
5. `/app/memory/HANDOFF.md`: the architecture, the owner's locked decisions §5 and rules §10, from before this job.
6. `/app/memory/PRD.md`: the phase log, newest first.
7. `/app/memory/test_credentials.md`: every login, including the newest sections at the top.
8. Each phase's `requirement.md` + `journeys.md` under `/app/memory/product/phase*/`, and each phase's QA report under `/app/memory/qa/phase*/`.
9. Release reports: `/app/memory/qa/release3…release7/` (`releaseN_report.md`, `owner_notes.md`).
10. `/app/memory/product/HANDOFF_builder_lab.md`: the builder-level lab, gate, boot and merge scripts, copied from /root because **/root may not survive a fork**. Branches and tags are in /app's git and are safe. Phase reports that exist only on branches (bk2_report.md, oa1_report.md, oa2_report.md) are read with `git -C /app show <branch>:memory/qa/phase<X>/<file>`. After a fork, run `git -C /app worktree prune` and re-add the worktrees.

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
- **Preview:** https://hindu-oa2-preview--14w2803g.preview.emergentagent.com (env_slug `flat-ledger-11--18pq6xp9`). The backend is on :8001, and the frontend is served by `node scripts/dev.js`.
- **Code:** /app (FastAPI backend `/app/backend`, React frontend `/app/frontend`, MongoDB).
- **Deploys auto-commit untracked files.** On 2026-12-05 the platform made commit `7709910 "Auto-generated changes"` on main (docs, test reports, e1_tests only; no app code change). Expect this after every publish.

## 3. What is LIVE right now
- **Release 7 was published by the owner on 2026-12-05 (about 16:18 UTC).** Code = tag `phase-release-7` (e82003a). main HEAD = 7709910 (the same code plus auto-committed docs).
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
  | R7 | as above | phase-release-7 (e82003a), published 2026-12-05 |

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
| 1 | bk2 | phase-bk2 (c17c937) | Demand, credit note and site visit numbers without gaps (services/gapless.py; the 3 server-error-only demand paths moved too) | DONE, gated. Report memory/qa/phaseBK2/bk2_report.md on the branch |
| 2 | oa1 | phase-oa1 (f95a751) | Owner app हिंदू: link/approve/unlink, /api/owner-app/v1 link (POST/GET poll), unlink, lock-state, me; Settings → Owner app card; permission `ownerapp.phone.link` (alias `ownerapp.link`), default only on the Super Admin (Owner's) role; staff_auth.pin_check shared with B3 | DONE, gated. Report memory/qa/phaseOA1/oa1_report.md on the branch |
| 3 | oa2 | phase-oa2 (aaa9f24) | Owner-app pipeline + first 5 reports: FIN-1 Money Position, FIN-2 Collections, FIN-3 Dues & Ageing, INV-1 Flat Status Board, PRJ-1 Project Snapshot; catalog, reports/{id}, health, unlock; per-person cache ≤ 3 min; 120/min fair use; Report health button; folded history | BUILT, gated, but **2 Must misses** (below). Report memory/qa/phaseOA2/oa2_report.md on the branch |

Worktrees: /root/bk2wt, /root/oa1wt, /root/oa2wt (also /root/cxwt, done). Lab evidence: /root/oa2/gate3, /root/oa2/cm_iso.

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

### 4b. NEXT TASK: phase-oa2-r1 (it was dispatched to web_app_dev_5 and was CANCELLED by the fork/deploy before it started any work)
Give a fresh builder this brief, on branch oa2 in /root/oa2wt. Main is now unfrozen because R7 is published, but still merge only after r1 passes.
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
   - Opening: Shri Ram Darbar / Hindu deity images (about 20, swipeable), no visible PIN box (the PIN is typed directly).
   - First link: company code + phone + PIN. Later opens: the person's own PIN.
   - FLAG_SECURE, offline view, unlink wipe.
   - Not built by the web builder.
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
- **Container restarts kill builder agents** and wipe `/tmp` and `/var/lib/kkt_lab`.
  - Never keep work in /tmp. Use /root worktrees and commit often to branches in /app's git.
  - OA0 was once lost in /tmp and rebuilt.
- **Builder agents run out of context** on big pockets (web_app_dev_2 did, at OA2). Two more stopped silently (web_app_dev_3 and _4 died mid-gate).
  - Give builders SHORT, well-scoped tasks.
  - Tell them to write a /root/HANDOFF_*.md and message you if context gets tight.
  - When one stops, check git log + /root/<pocket>/ files, then start a new instance (`web_app_dev` tool, new instance name such as web_app_dev_6) with a full brief. A stopped instance's name cannot be reused unless it finished.
  - The live builder names used so far: web_app_dev (old, stopped), web_app_dev_2 (out of context), web_app_dev_3 and _4 (stopped), web_app_dev_5 (cancelled).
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

## 9. How the orchestrator runs each pocket (keep the same way)
1. Load the `e4-product-spec` skill, then write `/app/memory/product/phase<X>/requirement.md` + `journeys.md`. Next free ids: **REQ-1171, JRN-665, Q-249**.
2. Add the feature row (next **F-104**) and the order line to overview.md.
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

## 12. The very last state before the fork
- R7 is published (owner confirmed by deploying, 2026-12-05).
- web_app_dev_5 was asked to do phase-oa2-r1 (§4b) and was cancelled before doing anything. Branch oa2 = aaa9f24 is clean.
- The owner's last message: "Detail guide banao, fork karna hai, detail kuch chhute na". He wanted this guide before forking.
- **First actions in the fork:**
  1. Read this guide.
  2. Start a new builder with the §4b brief (OA2-r1).
  3. Merge bk2 → oa1 → oa2 (§4c).
  4. Run the e2e tester.
  5. Run the Release-8 gate.
  6. Tell the owner "safe to publish".
  7. Continue the §5 roadmap without pausing.
