# Safe pause for publish: 2026-11-23 (tag `deploy-2026-11-23`, moved to the font / production-start fix round)

## HEAD deployed
- `main` at `06ee6a6`: the 3A fix pocket on top of 3A.
- The tag points at the commit that adds this file. That commit contains only this note.

## What's in it
- **Phase 3A, complete:** P5-first billing rule, Agreement gate / Desk / Home card, ₹0-stage markers, agreement kept across plan change, revision and transfer, and the P5-first GST rewind on plan change.
- **3A fix pocket (iteration_33):**
  - Amber "Home loan before agreement" on the payment form. It is also returned by `_headroom_warnings` and allocation-preview. It is a warning only and appears only on p5_first bookings that are not yet signed.
  - Spec wording for the "Account above 10 % before agreement — allowed, noted" line.
  - Spec wording for the Sales disabled reason, plus an Owner override hint.
- **Preview data only, made through audited paths (no code):**
  - 3ADEMO / 3ADEMO50 / 3ADEMO90 are assigned on Towers A, B and C through `POST /payment-plan-assignments`. They were run once with `tools/seed_3a_demo.py --plans-on-all-towers`.
  - Tester residue purged with `tools/purge_tester.py`: 16 bookings (BK-2627-3294…3310), 20 customers and 94 bills. Their numbers are in number_skips. BK-2627-3296, consumed by a failed tester create, is registered as a skip. Flats went back to Available with their cost intact.
  - Demo bookings kept: 3284 / 3285 / 3286 / 3288 / 3290 / 3293.
- **What could create demo data on production:** nothing in start-up or migration code creates demo plans or bookings.
  - `seed_3a_demo.py` runs only from the nightly demo refresh, behind `guard()`: `DEMO_AUTO_REFRESH=true` AND every served host is a demo host. billpe.com is excluded.
  - The only 3A start-up step is the one-time `billing_rule: "proportional"` tag on untagged bookings.

## Gates on this HEAD
- **3A targeted tests and guards:** 3A + D1/D4/D5/D6 guards (agreement_3a, billing_rule_3a, demo_refresh, cors_matcher / deny, 3sb, 3sb_review, 3s_storage, round3): **103 passed**.
- **Preview data:** tie-out 0 failed. Doc-series audit `broken: []` (invoice/2627 26, p5/2627 29, both consecutive). Story check 0 problems.
- **Older-DB checks:**
  - `oldmodel_copy_check`: **8/8**.
  - Billing-rule tag on a copy with 82 untagged bookings: 82 tagged `proportional`. A rerun changed nothing. The 6 p5_first bookings were untouched, with one audit row.
- **Build:** `yarn build` passes; the served bundle is `main.674c7005.js`, the same as the build, with no 3R code.
- **Deployment agent:** PASS, no blockers.
- **Full suite:** not rerun at this pause (instructed). The last run was at `d2c295e`: 1230 passed, with 1 known flaky test (`test_bills_vs_collection_default_equals_customer_status`).

## Not in it
- **Phase 3R (Royal finish):** none of it is deployed. It lives on branch `wip/3r` (commit on top of `06ee6a6`).

## Resume 3R
1. `git checkout wip/3r` (or `git merge wip/3r` into main).
2. **Done so far:**
   - `frontend/src/styles/royal.css`: GlassCard `.r-glass`, GlossTab `.r-gloss`, RunBorder `.r-run`; the ray sweep at 115° with ≤ 3 at once; the five-colour running border via `@property --r-angle`; pause, reduced-motion and no-backdrop-filter fallbacks.
   - `frontend/src/components/royal/index.jsx`: `useRoyal` hook (visibility + IntersectionObserver pause) and the wrappers.
   - It is not yet wired into any page.
3. **Next:**
   - Add `r-royal r-royal-bg` + `ref={useRoyal()}` to the roots of ReportsV3 (`reports-hub`), ReportSheet and Universal (`universal-page`).
   - Add `r-royal` to the mobile rail portal `<div className="u-wrap">`.
   - Add `r-glass r-glass-dialog` to the Drill `DialogContent`.
   - Then the PDF and Excel print equivalent in `reports_universal/book.py` / `viz.py`:
     - KpiCard top-light gradient + hairline highlight;
     - page wash in `_hf`;
     - a zero-height five-colour hairline flowable after each H1;
     - Excel header gradient fill + tab colours.
4. **Evidence:** PNG + webm in `memory/qa/phase3r/visual/`, the Q-91 Chrome trace, the Q-92 contrast numbers, and the Q-93 R1 checks + tie-out. Then the full suite, the build and the served bundle.

## Open items
- `test_bills_vs_collection_default_equals_customer_status` flakes under load: two reports are read a moment apart while another worker raises a bill. It passes alone.
- Lint: the `user` variable in `PostPayment.jsx` (line 160) is unused. The warning predates this work and isn't a blocker.


## Fix round after the failed InitialDeploy (root cause + fixes)
- **Root cause:** the platform did not ship `backend/docs/fonts/*.ttf`. The backend registered fonts at import (`reports_universal/book.py:38` → `services/elite/style.py:42` → `docs/fonts/NotoSerif-Regular.ttf`), so start-up crashed with a TTFError.
- **Simulation:** with ONLY git-tracked backend files minus `docs/` and all binaries (610 files, 0 ttf), the old code would hit the same missing path. The new code starts cleanly.
- **Fonts (`4f3e7df`):**
  - moved to `backend/assets/fonts`;
  - registered lazily (first PDF) and fault-tolerantly (`services/fonts.py`);
  - embedded subset fallback in `services/elite/_fontdata.py` (6 subsets, 181 KB raw, 268 KB module: Latin, Latin Ext-A, punctuation, ₹, ✓ ✗ ◆ ▲ ▼ → ≤ ≥ №);
  - System Health shows red "PDF fonts missing: …" when absent, logged once at start-up.
  - Also fixed: reportlab kept an earlier Type1 "Helvetica" when a canvas had touched it, so the classic PDFs now always get DejaVu (₹).
- **Other non-.py runtime reads, now ship-safe:**
  - `permissions.py:4`: route_perms is a .py copy (`route_perms_data.py`); the generator writes both and a test keeps them equal.
  - `services/alerts.py:16/22`: alerts.yaml has an embedded fallback (`services/alerts_default.py`, test-equal).
  - `routers/admin.py:887/913/927`: the /app/docs technical docs and `docs/build_docs_pdf.py` are optional and return 404 if absent.
  - `tools/story_seed.py:207`: the demo cover photo is optional.
  - `server.py:836` (git sha) and `server.py:872` (backup dir) already had fallbacks.
  - No runtime read of /app/memory, /app/frontend or /app/scripts.
- **Production start on an empty DB (`212df1d`):**
  - It creates the company shell, 8 system roles and the reference lists (payment modes, area/room/block/document types), plus the catalogue system items, settings defaults and the owner from OWNER_BOOTSTRAP_*.
  - No projects, flats, customers, bookings, payments, plans, bank accounts or demo users, and no demo marker.
  - The demo seed and the demo steps run only when ERP_PUBLIC_URL is a preview host AND the DB is empty or carries the demo marker.
- **Zero-data bug found by the smoke (`af5003a`):** the finance and project PDF books failed with `max()` on an empty month list. Fixed.
- **Legacy hold register (`c711997`):** "expiring" is now decided by hours left, not by comparing ISO strings with mixed offsets. This was the preview tie-out failure.
- **Evidence:**
  - Trimmed copy: health 200; owner login 200; demo login 401; masters empty; GST invoice PDF and Universal book PDF draw ₹ via the embedded subsets; System Health "PDF fonts missing".
  - Full copy: the same, with "PDF fonts: files present".
  - Empty-production smoke as the owner: 349 requests, 0 errors, 6/6 Universal books.
  - Gates: tie-out 0 failed, doc-series `broken: []`, story check 0 problems, oldmodel 8/8, 144 targeted tests pass, build OK, served bundle `main.b2af130e.js`, deployment agent PASS.
- **Open items:**
  - The deployment agent note says the platform may "migrate MongoDB data" on publish. Confirm the live DB starts empty, as the owner wants.
  - The Supabase line on a fresh prod is amber "waiting for the production project keys" (dormant), not red.
  - Pre-existing, data-dependent: `test_phase3f_engine::test_f5_project_statement_needs_project` fails with or without this round; the first project option has no rows.
- **3R:** still parked on `wip/3r`, unchanged.


## First-launch reset (the first publish copies the preview MongoDB into production)
- **Detection:** a production host (ERP_PUBLIC_URL not a preview host) AND the demo marker in DB_NAME. That combination means a copied preview database.
- **Lockdown while that holds:**
  - Only the OWNER_BOOTSTRAP owner can log in. Bootstrap creates or updates that owner from the live secrets even when users exist.
  - Every other staff or portal login is refused with "Setup in progress — the owner must finish the first-launch reset". Copied sessions get 401.
  - No scheduler starts: no leader loops (dues, reminders, emails, demo refresh, media / Supabase migration), no alert loop, no Supabase switch-on.
  - System Health is red: "This database is a copy of the preview — run First-launch reset".
  - Extra databases are listed as "safe to delete in the Database tab".
- **The reset:** Admin → Advanced → "First-launch reset" (Super Admin only), with the typed phrase `RESET TO CLEAN START`.
  - It drops DB_NAME's collections, re-runs the clean production start, writes an audit row, then removes the marker last.
  - It is crash-safe and can be re-run. It refuses (409) once the marker is gone or on a preview host.
- **Simulated first publish** (copy of test_database, billpe URL, trimmed files):
  - lockdown checks all pass;
  - the reset dropped 120 collections and 570,960 documents;
  - the owner logs in again, the demo admin is gone, the action is gone, and the data is clean;
  - empty-production smoke: 349 requests, 0 errors, 6/6 books.
- **Scratch databases on the preview Mongo:** none left to drop. Only test_database (478 MB), kkt_medium (435 MB), kkt_test (395 MB) and kkt_volume (225 MB) remain, as instructed; scratch DBs were already dropped after each run.

### Owner steps after publish
1. Open the live site and sign in with the OWNER_BOOTSTRAP email and password from the live secrets. No other login works yet.
2. If System Health / Admin → Advanced shows "This database is a copy of the preview":
   - open Admin → Advanced → First-launch reset;
   - type `RESET TO CLEAN START` and confirm;
   - sign in again with the same owner login.
3. The red line and the action disappear for good. Fill in the company details (GSTIN, PAN, address, logo) and the Masters, then create users for the team.
4. Optional: delete the extra databases listed in System Health (copies of kkt_medium / kkt_volume / kkt_test / test_database) in the Database tab.
