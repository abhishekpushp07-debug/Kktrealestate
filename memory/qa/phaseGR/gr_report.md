# Phase GR report: restore the unmerged branches after the fork (2026-12-05)

Tooling only. No app-code file on main changed and nothing was committed on main. Evidence: `/root/gr/` (scripts, logs, full manifests) and copies of the small files in `memory/qa/phaseGR/evidence/`.

## Result: PASS, with one explained, pre-existing gate failure (see Q-251)

| Tag | Tag object | Commit | Old hash (in tag message) | Branch | Source folder (now archived) |
|---|---|---|---|---|---|
| phase-release-7 | 4642155 | a6bdb26 | e82003a | main | /app |
| phase-bk2 | 87459b5 | f77f19e | c17c937 | bk2 | /root/old_wt/bk2wt |
| phase-oa1 | a94d245 | c38064f | f95a751 | oa1 | /root/old_wt/oa1wt |
| phase-oa2 | da38366 | e083069 | aaa9f24 | oa2 | /root/old_wt/oa2wt |

## How it was built
- `/root/gr/restore.py` + `/root/gr/build.py` use git plumbing only: a private index file per branch, `hash-object`, `write-tree`, `commit-tree`, `update-ref`. Main's index and working tree were never touched.
- **Tracked-type files** = `git ls-files -o --exclude-standard` on the folder with an empty index, so /app/.gitignore decides. `.env`, node_modules, `__pycache__`, `.ruff_cache` and builds were never carried. The trees' `.gitignore` files are identical to /app's.
- **bk2** = phase-release-7 + (R7 → /root/bk2wt):
  - outside the 4 doc paths: 18 adds (8 code/tools + 10 under memory/qa/phaseBK2), 7 edits (routers/demand_register.py, routers/visits.py, routers/waivers.py, services/agreement.py, services/dues_engine.py, services/ledger.py, services/waivers.py), 0 deletions;
  - inside memory/, backend/e1_tests/, test_reports/, e1_test_reports/: 26 main-only files kept, 104 files kept at main's version (in each case the worktree copy == /root/cxwt's older copy), 0 pocket edits, so 0 hand merges.
- **Finding: main a6bdb26 is NOT byte-equal to R7 outside the doc paths.** The fork rewrote preview host names in tracked files. `flat-ledger-11--18pq6xp9.preview…`, `x.preview…`, `flat-ledger-11.preview…` and even some UUIDs in perf docs became `hindu-oa2-preview--14w2803g…`.
  - Outside the doc paths this touched exactly 22 test files (backend/tests ×14, tests/ ×8) and no runtime app code.
  - For all 22, every differing line has the new host on main's side, and the worktree copy == the pre-fork copy.
  - **Decision:** keep main's version. Carrying the worktree copy would revert the fork rewrite and show up as a bogus change at the Release-8 merge.
  - These files are listed as a third exception class.
- **oa1** = bk2 + (/root/bk2wt → /root/oa1wt), exact: 23 adds, 21 edits, 0 deletions. **oa2** = oa1 + (/root/oa1wt → /root/oa2wt), exact: 59 adds, 17 edits, 0 deletions.
  - Neither delta touched an exception path: 0 three-way merges and 0 conflicts. (The build stops on any MANUAL case.)
- The full list of exception files, with each decision, is in [main_version_exceptions.md](main_version_exceptions.md): 26 + 104 + 22 = 152.

## Rows

| Row | Result | Evidence |
|---|---|---|
| JRN-665 | PASS. Branches main, bk2, oa1, oa2 exist. Annotated tags phase-release-7 (→ a6bdb26), phase-bk2, phase-oa1 and phase-oa2 exist, and each message names its old hash (e82003a, c17c937, f95a751, aaa9f24). | `evidence/tags.txt`, `git tag -n1` |
| JRN-666 | PASS. The manifest compare against /root/old_wt/{bk2wt,oa1wt,oa2wt} finds 0 unexplained differences on all three branches. Each branch has 152 differing files, all documented main-version exceptions whose branch blob == a6bdb26's. | `evidence/manifest_old_wt.log`, `/root/gr/manifest_{bk2,oa1,oa2}.tsv`, `main_version_exceptions.md` |
| JRN-667 | PASS. `git log --oneline main..oa2` shows exactly 3 commits: bk2 f77f19e → oa1 c38064f → oa2 e083069. `git diff phase-oa1 phase-oa2 --stat` (76 files) touches only owner-app files, tests, docs/owner-app, openapi/permission-matrix snapshots, event_registry, the isolation_proof/bk2_boot lab tools and memory/qa/phaseOA2. No booking or receipt code. | `evidence/jrn667.txt` |
| JRN-668 | PASS. `git diff a6bdb26 main -- backend frontend docs ':!backend/e1_tests'` is empty (0 files; the working tree is also 0 files). Preview /api/health: status ok, db ok, build a6bdb26. /api/openapi.json returns 200 (736,792 B). The website returns 200 and the sign-in page renders. Login was not exercised on preview, so that no session rows were written to the preview DB. Logins were exercised by the Q-251 suites on the lab copy. | `evidence/q250.txt`, `/root/gr/q250/preview_login_page.jpeg` |
| JRN-669 | PASS except 1 explained failure, the same on all 3 branches: `test_format_gate::test_backend_ruff_format_clean`. bk2: 32 passed, 1 failed. oa1: 67 passed, 1 failed. oa2: 81 passed, 1 failed. Details under Q-251. | `evidence/q251_*.result.txt`, `/root/gr/q251/*.log` |
| JRN-670 | PASS with a caveat. The /root/old_wt folders and every file in them are mode a-w (0 entries with a write bit), and a non-root write is refused. The SHA-256 seal of 18,958 files is unchanged after all the work. **Caveat:** the container gives root CAP_DAC_OVERRIDE and no CAP_LINUX_IMMUTABLE (`chattr +i` is refused), so root can still write. The seal (`cd /root/old_wt && sha256sum -c --quiet /root/gr/old_wt_seal.sha256`) is the check that matters. `/root/gr/kkt_branches.bundle` (154 MB) passes `git bundle verify` ("okay"), with 4 tags + main/bk2/oa1/oa2 and complete history. | `evidence/jrn670.txt`, `evidence/bundle_verify.txt` |
| Q-249 | PASS, 0 unexplained (Must 0). SHA-256 + mode of every tracked-type file, 3 branches. Checked twice: before the move (/root/*wt) and after it (/root/old_wt/*wt). | `evidence/manifest_pre_move.log`, `evidence/manifest_old_wt.log` |
| Q-250 | PASS. 0 app-code files changed on main, health ok, build a6bdb26 == main HEAD, openapi 200. | `evidence/q250.txt` |
| Q-251 | See below. 1 failure on each branch: pre-existing on main and caused by the fork, not by the restore. It is not a known flake. | `evidence/q251_*.result.txt` |

## Q-251 details
- **Run:**
  - Each restored worktree in turn, `-n 1` (1 worker; Mongo-safe).
  - Snapshot source = scratch copy `kkt_gr_src` of `kkt_oa2_src`, test DB `kkt_gr_test`, port 8061. Never test_database.
  - Both scratch DBs were dropped afterwards.
- **Suites run:**
  - BK2: test_bk2_numbers, test_bk_numbers, test_phase3e_visit_hours, test_phase3e_waivers.
  - OA1 (+BK2): test_oa1_owner_app, test_mc2_company, test_phase_4.
  - OA2 (+OA1 +BK2): test_oa2_owner_app_reports.
  - On every branch: test_oa0_docs + the static gates test_format_gate, test_permission_matrix, test_openapi_snapshot, test_index_snapshot, test_mc0_scope.
- **The single failure, `test_backend_ruff_format_clean`:**
  - `ruff format --check` wants to re-wrap 5 test files: test_kkt_erp.py, test_phase_11b.py, test_phase_1_5.py, test_phase_8b.py, test_phase_c_refocus.py.
  - The fork's longer host name pushed their `BASE_URL = …` lines past ruff's wrap point.
  - The failure is identical on main a6bdb26 (`evidence/ruff_format_main.txt`: "5 files would be reformatted").
  - The pre-fork /root/old_wt/bk2wt passes (`evidence/ruff_format_old_bk2wt.txt`: "722 files already formatted").
  - The branches carry main's version of these files on purpose (see "Finding" above).
- **Side check, the 14 fork-rewritten backend test files run on bk2 (main's versions):** 159 passed, 2 failed.
  - Failing: `test_round3.py::test_d4_copied_preview_url_on_the_prod_site_stays_dormant_red` and `::test_d4_matching_host_switches_on_preview_and_prod`.
  - Cause: the fork rewrote only the ERP URL half of the (erp, host) pairs, so the test's host pair no longer matches.
  - This also fails on main. The evidence is `evidence/fork_rewritten_tests_bk2.result.txt`.
- **Recommendation (not done: main is out of scope here):** a tiny tooling pocket before the Release-8 gate.
  - `ruff format` the 5 files.
  - Restore consistent host pairs in `test_round3.py` (or the old `x.preview…` / `flat-ledger-11.preview…` fixtures).
  - Do it on main, then rebase or merge it into the stack.

## Other notes
- /root/bk2wt, /root/oa1wt and /root/oa2wt are fresh worktrees of the restored branches, with .env copies and the node_modules symlink, and `git status` is clean.
  - They are sparse: `memory/qa/phase3r/` (old traces and videos, about 110 MB each, not read by any test or tool) is not checked out, to keep the disk above 1.5 GB.
  - Sparse checkout set `extensions.worktreeConfig=true` in /app/.git/config. Main's checkout is still full.
- `git gc` packed /app/.git: 180 MB → 150 MB. Reachable objects are unchanged.
- Disk free at the end: 1.7 GB on /app and /root (the same device). The lowest point was 1.6 GB, just after the three checkouts.
- `/root/bkpytest.sh` still points at `/root/bkwt` (which does not exist), as it did before the fork. HANDOFF_builder_lab §5 quotes it verbatim.
- /root/cxwt was left in place as the reference "older copy". Its .git pointer is dead; don't run git in it.
