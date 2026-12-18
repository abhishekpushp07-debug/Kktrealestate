# GR5 report: git history back after fork #6 + post-fork chores (2026-12-18 20:31–20:47 UTC)

Builder: web_app_dev (fork-#6 job, new instance). Git + docs + environment only: no file outside memory/ changed on main, no app-code change, no preview-DB write by this pocket (merge_check's own scratch copy `kkt_merge_proof` was dropped by it). Evidence: `evidence/` (copies of /root/gr5/*). Brief: [requirement.md](../../product/phaseGR5/requirement.md), [journeys.md](../../product/phaseGR5/journeys.md). Method: phaseGR4.

## Numbers
| What | Value |
|---|---|
| Start state (20:31 UTC) | main = 2019553 only (1 ref), no gc/repack, no index.lock; HEAD unchanged until the merge (no platform auto-commit meanwhile) |
| Bundle (08:50 UTC) | `/root/gr/kkt_branches.bundle` 242,865,649 B, sha256 52547d08…; 206 list-heads lines = `HEAD` + `worktrees/cnt1wt/HEAD` + 82 heads (incl. main 7bc905e5) + 122 tags → **203 refs other than main** (81 branches + 122 tags) |
| Refs restored | **203** (`git fetch --no-tags` with 203 explicit `+ref:ref` refspecs, rc 0; tag objects kept as the same objects) |
| main | merge commit **193ebf49**; parents **2019553** (1st) and **7bc905e5** (2nd); tree 9015f8d5 = 2019553's tree |
| Tag | **phase-gr5** = tag object c8ee01e5 → 193ebf49 (message names 2019553 and 7bc905e5) |
| mem1 | **b4cbff28** on 193ebf49 (was 8c1a18c6, lost) |
| Local refs now | 206 = 203 + main + phase-gr5 + mem1 (83 branches + 123 tags) |
| Off-box stamp | **20261218T204053Z**, 66 files, 259,020,194 B, bundle rebuilt from --all (246,683,691 B, sha256 09802f2f…), ref_count 206, newest_tag phase-gr5; pruned 20261218T085040Z (keep-1). It carries main = fb9ad8e5 (the first GR5 docs commit); this report's stamp-id commit is **1 commit past the stamp** |
| Restore-check | rc 0: refs 206, refs_missing [], sha_bad [], ref_count 206, local_refs_changed_since_upload 0, partial_ignored [] (`evidence/ob2_restore_check.log`) |
| Pre-GR5 bundle | kept as `/root/gr/kkt_branches_fork6_pre.bundle` (hard link of the 08:50 file, sha256 52547d08…) |
| Disk free (/app = /root) | 3.7 GB at start → 3.2 GB after |
| Worktrees | /app (main) + /root/mem1wt (mem1); dead archive /root/old_wt6/mem1wt |

## Quality requirements
| Q | Must | Measured | Result |
|---|---|---|---|
| Q-1686 Integrity.Refs | 0 | 203 bundle refs vs /app: **0 missing, 0 at another SHA**; extra only main + phase-gr5 (+ mem1 after the rebuild) (`evidence/q1686.txt`) | PASS |
| Q-1687 Main.Untouched | 0 / 0 | `git diff 2019553 main -- . ':!memory'` = **0** lines (whole diff 0 before the docs commit); `git diff 7bc905e5 2019553` = 86 paths: memory/ 69, tester files + test reports 13, mobile/qa evidence 3, empty root file `Web` 1, **app code 0** (`evidence/q1687_classes.txt`) | PASS |
| Q-1688 Work.NotLost | 0 | 5 paths in the dead folder differ from 7bc905e5; 5 saved byte-equal in `/root/gr5/mem1wt_uncommitted/` (`evidence/mem1wt_uncommitted.sha256`, `sha256sum -c` in the old folder OK) and named below → **0 unsaved** | PASS |
| Q-1689 Backup.Restorable | 0, counts equal | refs_missing 0 + sha_bad 0; ref_count 206 = local refs 206 | PASS |
| Q-1690 Secrets.NotInGit | 0 | the scan over the 84 files copied into memory/forkpack/root/ (OB2 patterns + every .env secret value + credential literals + connection strings with credentials + provider-key shapes): **0 hits**; 2 source files skipped (below) | PASS |
| Q-1691 Media.Available | 0 | part B: pph1_probe on test_database after the one restart: **2 of 2** media objects answer (SGH cover + photo 192a0040…, image/jpeg 260,548 B each), **0 non-OK** | PASS |

## Diff by kind (`git diff 7bc905e5 2019553`, scratch bare clone on the overlay)
- memory/ docs (incl. the host rewrite): 69 (memory/qa 57, memory/product 8, memory/mobile 2, PRD.md, HANDOFF.md).
- Tester files + test reports: 13: `backend/e1_tests/` 5 (4 added: test_tscheck_aplc_lifecycle, _bkalife_owner_app, _r1220_release, _sec1_scope; 1 modified: _apt_owner_app_track), `e1_test_reports/` 6 (iteration_89–91 added; 19, 21, 62 host rewrite), `test_reports/` 2 (iteration_20, 25 host rewrite).
- mobile/qa evidence: 3 (`apbl/r1_q1610_app.json`, `apq/calls_after.json`, `apq/calls_before.json`): the fork's host rewrite, which even replaced booking UUIDs inside query strings with the slug (evidence files only).
- Other: 1: `Web`, an empty 0-byte file at the repo root (blob e69de29, mtime 20:26:29 UTC, made by the platform before the init). Not code, read by nothing. Left as is (main's tree must equal 2019553).
- **App code: 0.** Host-rewrite pairs seen: 32 × `kkt-realty--40ju7ct1.preview…` → `kkt-erp-fork--2bt8g00f.preview…` in the non-memory files.

## Journeys
| JRN | Expected | Seen | Result |
|---|---|---|---|
| JRN-1128 | 203 refs other than main at the bundle's SHA (+ mem1, phase-gr5); phase-release-12.2.1 → 7bc905e5; 0 missing, 0 other SHA | 203 at the bundle's SHA; phase-release-12.2.1 (lightweight) → 7bc905e5; 0 / 0 | PASS |
| JRN-1129 | parents 2019553 + 7bc905e5; diff empty; 12.2.1 ancestor of main; phase-gr5 on it | 193ebf49, parents 2019553 7bc905e5; `git diff 2019553 main` 0 lines; `merge-base --is-ancestor phase-release-12.2.1 main` ok; phase-gr5 → 193ebf49. Status, untracked list and unstaged diff identical before/after the merge | PASS |
| JRN-1130 | only tester files, reports, memory/, host rewrite, mobile/qa | 69 / 13 / 3 + `Web` (empty file, see above); app code 0 | PASS (note: `Web`) |
| JRN-1131 | leftovers saved + named; `git diff phase-gr5 mem1 --stat` only test_ci_build.py (+ MEM1 docs); byte-identical; build.js unchanged; status clean | see "mem1" below | PASS |
| JRN-1132 | runners in forkpack/root/; secret files absent + named; scan 0 | 84 files copied, 2 skipped (named below), scan 0 | PASS |
| JRN-1133 | new complete stamp; ref_count = local; [] / []; newest tag phase-gr5; old bundle kept until it passes | 20261218T204053Z complete (66 files); 206 = 206; [] / []; newest_tag phase-gr5; the 08:50 bundle kept as kkt_branches_fork6_pre.bundle | PASS |
| JRN-1134 | health 12.2.1; web, openapi, Expo 200 (title "Hindu"); SERVED == FRESH; FRONTEND == HEAD; memwatch every ~10 s | merge_check gr5 rc 0: `health ok db ok build 193ebf49 HEAD 193ebf49 MATCH`, `openapi 200`, `SERVED == FRESH` (main.846fb09c.js on :3000 and public), `expo restarted`, `Expo preview 200`, `dotslash cache removed`, isolation proof 428 GET routes 100 % coverage, Leaks 0, 5xx 0, `FRONTEND == HEAD`. Public: web 200, /api/health 200 (12.2.1, build 193ebf49), /api/openapi.json 200, Expo 200 `<title>Hindu</title>`. memwatch restarted 20:35 (a line every 10 s) | PASS |
| JRN-1135 | report lists all; commit memory/ only; test_credentials.md not in git | this file; the docs commit touches memory/ only (`git show --stat`); `/app/memory/test_credentials.md` present (48,692 B), ignored by `.gitignore:80` | PASS |

## mem1
- `git archive 7bc905e5` (8,932 files) into a scratch dir on the overlay, `diff -rq --no-dereference` against the dead `/root/mem1wt`, skipping node_modules, .env, __pycache__, the tool caches, .git and build. Skipped items present: `backend/.env` (symlink to /app/backend/.env), `frontend/node_modules` (symlink). 0 files only in the archive (the old folder was not sparse). No git command ran inside the old folder.
- **Differing paths (all saved in `/root/gr5/mem1wt_uncommitted/backend/tests/`):**
  - `backend/tests/test_ci_build.py` (differs: the MEM1 change, +31 −3, mtime 09:10:42 UTC) → committed onto mem1;
  - `backend/tests/.flat_claims.json`, `.load_sensitive.lock`, `.migration.lock`, `.record-sgh-photos.lock` (only in the folder; gitignored test-run state, the 3 locks empty) → not committed.
- No memory/ doc in the folder differs from 7bc905e5, so mem1 carries no doc. `frontend/scripts/build.js` is identical in the folder, on 7bc905e5 and on mem1.
- Branch `mem1` = **b4cbff28** (parent 193ebf49 = phase-gr5), message "MEM1 (rebuilt after fork #6 from /root/mem1wt; was 8c1a18c6): the CI build test uses build.js's own defaults, as the deploy does". `git diff phase-gr5 mem1 --stat`: `backend/tests/test_ci_build.py | 34 +++++++++++++++++++++++++++++++---` (1 file, 31+, 3−). `cmp` with `/root/old_wt6/mem1wt/backend/tests/test_ci_build.py`: equal.
- The dead folder moved to `/root/old_wt6/mem1wt`, `chmod -R a-w` (0 writable non-link entries), seal `/root/gr/old_wt6_seal.sha256` (8,937 files) + `.links` (2). Kept (disk allows). `git worktree prune`, then a fresh `/root/mem1wt` the HANDOFF_builder_lab §0 way (no-checkout → sparse `/*` `!/memory/qa/phase3r/` → checkout, both .env copied, node_modules linked): 309 MB, `git status` 0 lines.
- Fact for the next pocket (MEM1): `/root/mem1/suite_8c1a18c6/` holds a finished full sa run on the old 8c1a18c6 at 10:05 UTC (646 + 410 + 551 + 486 passed, "FAILED:" empty). The rebuilt b4cbff28 has the same test file on the same app tree; whether that run counts is the orchestrator's call.

## Forkpack (FK6 step 1)
- Copied into `memory/forkpack/root/` (84 files, 360 KB): 42 of the 44 `/root/*.sh` (memwatch.sh included), 30 `/root/HANDOFF_*.md` (incl. HANDOFF_gr5.md), and into `root/ka/` the 12 `/root/ka/*.sh` + `*.py`.
- **Skipped (hold a secret; not copied): `/root/a35d.sh` (credential literal at line 11 + a live .env secret value), `/root/a35e.sh` (credential literal at line 31 + a live .env secret value).**
- `tags.txt` 101 → 123 lines, `branches.txt` 66 → 83 (0 old tag lines changed; branch lines changed: main → 193ebf4, bkal1 f7027f0 → 3a6e069), SHA256SUMS regenerated for the same 25 files + the 84 `root/` files (`sha256sum -c` OK), README: a `root/` row + History line "fork #6 restore: OK". The patch `main_r7_to_main.patch.gz` is not regenerated.
- Pre-existing, outside this pocket: the preview demo-login passwords already appear in many tracked files on main (backend, frontend, docs). Not changed here.

## Docs
- FORK_GUIDE §2: the preview line (env_slug `kkt-erp-fork--2bt8g00f`, new Expo URL) and a new "Git after fork #6 (phase GR5)" bullet. HANDOFF_builder_lab §0: the new hashes table + the rebuild commands. FORK_START_HERE.md and the top of FORK_GUIDE were not edited.
- The docs commit (by pathspec, memory/ only) also carries root's uncommitted `memory/product/phaseGR5/`.
- LOC: docs only (0 code lines added or removed); 1 branch rebuilt (mem1).

## Open for root
- `/root/gr/kkt_branches_fork6_pre.bundle` (243 MB) may now be deleted (the new stamp restore-checks clean); kept for root to decide. `/root/old_wt6/mem1wt` (418 MB, read-only) is kept; deleting it would bring disk free to ~3.6 GB.
- The empty root file `Web` (platform, 20:26:29) is in main's tree; harmless, left as is.
- merge_check restarted the backend at ~20:36, i.e. after the owner's ERP_PUBLIC_URL save (20:34:11); part B still does its own single restart.

## Part B (after the orchestrator's go; the owner saved the ERP_PUBLIC_URL test slot 2026-12-18 20:34:11 UTC, live slot untouched since 2026-11-22)
- `secrets_list`: ERP_PUBLIC_URL updated_at test 2026-12-18T20:34:11Z, live 2026-11-22T23:54:22Z. No key value and no .env line was read out or edited by this pocket.
- One backend restart 20:46:58 UTC → health 200 at 20:47:04; startup `{"phase": "done", "done": true, "started_at": "2026-12-18T20:47:02Z"}`; version 12.2.1, build 602e366f.
- Storage state (the running backend's own log, after that restart): `[3SB] site verified (self-check via kkt-erp-fork--2bt8g00f.preview.emergentagent.com)` then `[3SB] supabase switch-on: {'switched_on': True, …}`. So the self-check used scheme + netloc and ignored the saved `/login` path. `/api/health` has no storage field. The storage card in System Health (`/api/admin/…`, `supabase_storage`) needs a staff sign-in, i.e. a preview-DB write (session + sign-in history), which this pocket's brief excludes, so it was not read.
- `{new host}/api/health/host-proof` without a nonce → `{"ok":false}` HTTP 200, by design (ok only for a 32-char nonce present in this database; the backend's own self-check above is the real proof).
- pph1_probe.py → see Q-1691 (2/2 OK, 0 non-OK). The probe reads objects through storage.get_object (no HTTP status codes; OK = what a 200 serves).
- Raw ERP_PUBLIC_URL uses (non-test backend code), for the URL1 pocket; measured links on preview with the saved value:
  - `services/messaging/reminders.py:87`: `{base}/api/docgen/shared/{token}` → `…/login/api/docgen/shared/<token>`; GET of that shape on preview = 200 text/html (the SPA catch-all, Landing), not the document (the correct `/api/docgen/shared/abc` = 401 LINK_INVALID JSON). The customer reminder's document link is broken on preview.
  - `routers/messaging.py:289`: the same shape for the template preview (`…/login/api/docgen/shared/preview`), shown to staff only.
  - `routers/signup.py:90` → `services/company_signup.py:278`: owner PIN reset email link `{base.rstrip('/')}/owner-reset?t=<tok>` → `…/login/owner-reset?t=<tok>`; on preview that URL is 200 text/html = Landing (ErpApp `path="*"`), so the reset can't be completed from the email.
  - `routers/portal.py:118` (`utils.public_url`): `erp_url` returns the configured value raw (its host is compared, the path is kept) → `…/login` on preview. It still opens the sign-in page; the route is 404 today (public surfaces parked).
  - Hostname-only or scheme+netloc users (not affected): `supa.py:109, 168, 262`; `utils.py:69`; `routers/demo_refresh.py:53, 70`; `seed.py` (via supa.env_name); `tools/d4_latency_ab.py:19` (tool).
- Live shape (not read; no agent can read the live slot): the docs record `ERP_PUBLIC_URL=https://billpe.com` (15 mentions in memory/), no path. With exactly that value all four raw uses give correct links; a trailing `/` would give `//api/docgen/…` in the two docgen links (the owner-reset link strips it). `REACT_APP_BASE_PATH` and `PUBLIC_URL` are shared single-slot keys = `/` (the same value the preview .env carries), so live has no base path today; the backend links ignore REACT_APP_BASE_PATH (an `/owner-reset` link would need it if a base path were ever set; `/api/...` links would not).
- Observed (read-only public GET): `https://billpe.com/api/health` → version **12.2.1**, transaction_mode multi-document-transaction, uptime ~1,663 s at 20:48 UTC. FORK_START_HERE §2 still says live runs 12.0.2.
