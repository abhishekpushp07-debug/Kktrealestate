# Phase GR2 report: stack restored after fork #3 (2026-12-06)

Result: **PASS.** bk2, oa1, oa2 and the 8 oa2-r1 commits are back in /app's git, byte for byte, from `/app/memory/forkpack/`. No app code changed and nothing was merged. Work ran 13:15–13:35 UTC. Evidence is in this folder, and working files are in /root/gr2/.

## 1. Git state (JRN-679, JRN-680)

| Tag | Tag object | Commit | Older hashes named in the message (orig; after fork #1) | Branch |
|---|---|---|---|---|
| phase-release-7 | 4cbbb65 | 95ea52b | e82003a; a6bdb26 | main |
| phase-bk2 | 6e67061 | 4e207ce | c17c937; f77f19e | bk2 |
| phase-oa1 | 4ad7fec | 58f68c0 | f95a751; c38064f | oa1 |
| phase-oa2 | 031c136 | f624c50 | aaa9f24; e083069 | oa2 |

`git log --oneline main..oa2` shows 11 commits. They are in the same order and have the same subjects as forkpack/stack_commits.txt:
- 4e207ce bk2
- 58f68c0 oa1
- f624c50 oa2
- b3e7838, 05819a7, 48b80e0, 7face38, 093267a, 7dd0656, b9eadf0, **bfb79f1** (the oa2 tip; the old tip was f025368)

There is no `phase-oa2-r1` tag. That tag belongs to OA2-r1.

**`git am --3way`:** all 11 patches applied clean (logs: am_*.log). There was no 3-way fallback and no conflict, so REQ-1194 had nothing to record.

**Worktree:** there is one worktree, `/root/oa2wt`, on branch oa2.
- It was made with `--no-checkout` plus a sparse `'/*' '!/memory/qa/phase3r/'`, then `read-tree -mu HEAD`. 89 phase3r files are skip-worktree.
- It has the .env copies and the `frontend/node_modules` → /app symlink.
- The lab edit (`backend/tools/lab/oa2r1_lab.py`) was re-applied and left **uncommitted**.
- The r1 evidence was extracted to `memory/qa/phaseOA2/r1/`, 55 files, **untracked**.
- `git status` matches forkpack/oa2wt_status.txt exactly.
- Side effect: `git sparse-checkout` set `extensions.worktreeConfig=true` in /app/.git/config. This is git config only, not a tracked file.

## 2. Integrity (Q-258, JRN-681)
- **STACK OK:** `git diff --name-only 95ea52b oa2` equals forkpack/stack_files.txt (135 files).
- **Manifest** (`manifest.py` → `manifest.tsv.gz`, `manifest.log`):
  - 190 paths: the 135 stack files (they include the lab-edit file) plus the 55 evidence files.
  - Each path's SHA-256 in /root/oa2wt was compared with /root/old_wt2/oa2wt.
  - **0 differences.** I ran it again after the tests and still got 0.

## 3. Main untouched (Q-259, JRN-682)
- main = 95ea52b. `git diff 95ea52b main` is empty.
- `/api/health` returns ok with build **95ea52b**, both on localhost and on the preview URL. `/api/openapi.json` returns 200.
- No supervisor restart was done.
- **Before GR2 started, main already had tracked-file changes that GR2 did not make** (saved in /root/gr2/main_status_before.txt). Their checksums are unchanged by GR2:
  - **5 test files re-wrapped at 12:54:09 UTC**, 16 s after the 12:53:53 "post fork init" commit:
    - test_kkt_erp.py
    - test_phase_11b.py
    - test_phase_1_5.py
    - test_phase_8b.py
    - test_phase_c_refocus.py
    - These working-tree copies are byte-equal to the fork-#2 copies with only the host replaced, and they already pass `ruff format --check`.
  - `memory/product/FORK_GUIDE.md` and `overview.md` (orchestrator edits).
- **Tracked docs GR2 changed on purpose, as the brief asked:**
  - `memory/forkpack/README.md`: the restore-OK line. This file is not in SHA256SUMS, so `sha256sum -c` stays OK.
  - `memory/product/FORK_GUIDE.md` §2: the git table, preview slug, old_wt2 and bundle lines. I did not edit START HERE or §12.
  - `memory/product/HANDOFF_builder_lab.md` §0: the table, bundle and folder lines.
  - The `memory/qa/phaseGR2/` folder is new and untracked.

## 4. Tests (Q-260, JRN-683)
**Setup:**
- Tests ran in /root/oa2wt using `suites.sh`. It starts a **private mongod on overlay** (/var/lib/kkt_lab, removed afterwards) with a copy of kkt_oa2_src named `kkt_gr2_src`, and uses the test DB `kkt_gr2_test`.
- The preview Mongo was only read, by mongodump of kkt_oa2_src. test_database was never used, the shared disk was not used for DB copies, and the 409-connection cap was not touched.
- Each run used `-n 1` (1 xdist worker), with a private backend on :8091.

**Files run:** the same 14 files as the OA2-r1 gate (`test_oa0_docs`, `test_oa1_owner_app`, `test_oa2_owner_app_reports`, `test_oa2r1_cold_gate`, `test_permission_matrix`, `test_phase_4`, `test_mc2_company`, `test_audit_history`, `test_no_hardcoded_credentials`, `test_format_gate`, `test_openapi_snapshot`, `test_index_snapshot`, `test_mc0_scope`, `test_bk2_numbers`), plus `test_round3`.

| Run | Result |
|---|---|
| sa (standalone mongod) | 120 passed, 3 failed |
| rs (replica set, KKT_TXN_STRICT=1) | 120 passed, 3 failed |
| own files, verbose (-rA) | 42 passed, 0 failed: test_bk2_numbers 3, test_oa0_docs 4, test_oa1_owner_app 6, test_oa2_owner_app_reports 14, **test_oa2r1_cold_gate 15** |

**The 3 failures are the known fork-rewrite failures.** They are named here and were not fixed:
1. `test_format_gate::test_backend_ruff_format_clean`: "5 files would be reformatted": test_kkt_erp, test_phase_11b, test_phase_1_5, test_phase_8b, test_phase_c_refocus. The branch has 95ea52b's committed copy of these files.
2. `test_round3::test_d4_copied_preview_url_on_the_prod_site_stays_dormant_red`: the erp URL was rewritten to owner-pulse, but the host half stays flat-ledger-11.
3. `test_round3::test_d4_matching_host_switches_on_preview_and_prod`: the same split pair.

No flakes came up, so nothing was rerun alone.

## 5. Files the fork-#3 rewrite changed vs the fork-#2 folders (REQ-1199; input for TF)
**Method** (`host_rewrite.py`, `classify_other.py`):
- Every tracked file in 95ea52b, except the 135 stack files, was compared with /root/old_wt2/oa2wt (and also with oa1wt and bk2wt).
- The old bundle's a6bdb26 holds the **old** content for every one of these files (196/196). So the changes came from fork #3.

**Summary:**
- **5,812 files are the same.**
- **70 differ only by `hindu-oa2-preview--14w2803g` → `owner-pulse--9wex5o8j`.**
- **122 .py files were re-formatted** (106 by formatting only, 16 by formatting plus the host change). The AST is identical, so the code means the same.
- 4 docs have real edits: PRD.md, FORK_GUIDE.md, HANDOFF_builder_lab.md, overview.md.
- 118 files are absent in the old folder: 89 sparse phase3r files plus files added after fork #2, such as forkpack/.
- **No runtime app code differs** (backend app modules and frontend/src are all "same").

**A. Host rewrite only, outside memory/ (22 files; TF input):**
- backend/e1_tests: test_d5_hard_guard_gate.py, test_tscheck_3v_storage_files.py, test_tscheck_b3_session_end.py, test_tscheck_rc2_host_spoof.py
- backend/tests: test_b4_backup.py, test_cors_matcher.py, test_dr_off.py, test_first_launch.py, test_phase3sb.py, test_phase3sb_review.py, test_prod_seed.py, test_publish_hold.py, **test_round3.py** (D4)
- e1_test_reports/iteration_19.json, iteration_21.json, iteration_62.json; test_reports/iteration_20.json, iteration_25.json
- tests/e2e_3d/h.py, tests/e2e_3d1/h.py, tests/e2e_3d2/h.py, tests/e2e_3t/h.py

**B. Host rewrite plus re-format, outside memory/ (9 files):**
- **backend/tests: test_kkt_erp.py, test_phase_11b.py, test_phase_1_5.py, test_phase_8b.py, test_phase_c_refocus.py** (the format-gate 5). In 95ea52b they are black-style 88-column. /app's *uncommitted* working-tree copies are the old ruff layout plus the host change, and already pass ruff.
- tests/kkt2a: explore.py, explore2.py, explore3.py, explore4.py

**C. Re-format only, outside memory/ (87 files):**
- frontend/scripts ×18
- tests/e2e_3d ×12, e2e_3d1 ×10, e2e_3d2 ×15, e2e_3t ×15
- tests/phase3f_public ×12
- tests/f2_public, kkt2a, kkt2bc, preview ×1 each
- tests_e2e/clickthrough/story.py

The full list is in `other_classified.json`. These paths are outside ruff's gate scope: only the 5 files in B fail the gate.

**D. Inside memory/:**
- 48 files with the host rewrite only (HANDOFF.md, ALL_PHASES_TODO.md, phase1/resume.md, qa lighthouse/loadtest/automation logs; full list in `host_rewrite_files.txt`).
- 7 files with host plus format (qa/*.py helpers).
- 19 files with format only (18 under qa/, plus product/db_audit/probe.py).

The lists for oa1wt (70 host-only) and bk2wt (25; it is a sparse folder) are subsets of the oa2wt list.

## 6. Folders, bundle, disk, lab DBs (JRN-684)
**Old folders:**
- `/root/old_wt2/{bk2wt,oa1wt,oa2wt}` were moved there unchanged and set to `chmod -R a-w`.
- Seal: `/root/gr/old_wt2_seal.sha256` (14,416 files) plus `old_wt2_seal.links` (3 node_modules symlinks). `cd /root/old_wt2 && sha256sum -c --quiet /root/gr/old_wt2_seal.sha256` is OK, also after the tests.
- A non-root write is refused with "Permission denied". Root can still write because the container has cap_dac_override, and `chattr +i` is not permitted (no CAP_LINUX_IMMUTABLE). The seal is what detects a change.

**Bundles:**
- `/root/gr/kkt_branches.bundle` is new (155 MB, `--all`, 13:30). `git bundle verify` is okay and lists main, bk2, oa1, oa2, the 4 tags and worktrees/oa2wt/HEAD.
- The old bundle was renamed to `/root/gr/kkt_branches_fork2.bundle` and kept.

**Disk:**
- 1.8 GB free at the start, 1.6 GB after the worktree.
- A temporary bare fetch of the old bundle (/root/gr2/oldb, 147 MB) took it to 1.4 GB for about a minute. It was deleted right away.
- **`/root/old_wt` (fork-#1 archive, 1.1 GB) was deleted at 13:30 UTC**, after every step-4 check had passed.
- 2.5 GB free at the end.

**Lab DBs** in the preview Mongo: kkt_r5_src, kkt_volume, kkt_oa2_src, kkt_cx_src, kkt_r1_vol and kkt_oa2_diag are present. kkt_test_migtest (10 MB) is also present. GR2 made no DBs in the preview Mongo.

## 7. Unexpected findings
1. **Fork #3 re-formatted 122 tracked non-app .py files** into 95ea52b, on top of the host rewrite. No app code was affected (AST-identical).
2. **Main had 5 uncommitted re-wrapped test files** from 12:54:09 UTC, made by neither GR2 nor the brief. They already pass ruff, so TF could simply commit them. The orchestrator should decide.
3. `extensions.worktreeConfig=true` is now in /app/.git/config (from the sparse worktree; harmless).
4. The read-only setting on old_wt2 does not stop root (see §6).
