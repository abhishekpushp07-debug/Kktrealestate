# Phase GR3 report: stack restored after fork #4 (2026-12-06)

Result: **PASS.** bk2, oa1, oa2 and the 10 oa2-r1 commits are back in /app's git on top of the fork-#4 commit cd3112c, from `/app/memory/forkpack/`. Every stack file is byte-identical to the old bundle. No app code changed, no tracked file outside memory/ changed on main, nothing was merged. Work ran 18:45–19:05 UTC. Evidence is in this folder; working files are in /root/gr3/ (steps.md, logs).

## 1. Rows

| Id | Result | Evidence |
|---|---|---|
| JRN-714 | PASS. Branches main, bk2, oa1, oa2. Tags phase-release-7 (= cd3112c), phase-bk2, phase-oa1, phase-oa2, phase-oa2-r1; each message names its older hashes (table §2) | tags_new.txt |
| JRN-715 | PASS. `git log --oneline main..oa2` = 13 commits; subjects equal the old bundle's 95ea52b..4c88561 in the same order (`diff` empty). phase-oa2-r1 = top commit 99c8f00 | am_*.log |
| JRN-716 | PASS. 135 paths differ old 95ea52b → cd3112c: a 29, b 101, c 5, **d 0** (§3) | r7_vs_new.txt, classes.txt |
| JRN-717 | PASS. Per tag: the only differing paths are the 135 main-changed ones, each equal to cd3112c's content; stack paths 25 / 69 / 131 / 220 all SHA-256 identical; 0 `am` stops, 0 files changed by both TF and the stack (§4) | tree_proof.json, stack_ok.txt |
| JRN-718 | PASS. `git diff cd3112c main -- ':!memory'` empty; `git status --porcelain -- ':!memory'` empty; /api/health ok build cd3112c (localhost and preview URL), /api/openapi.json 200, frontend 200. Login was NOT tried, because a login writes a session row into test_database (no-write rule) | §5 |
| JRN-719 | PASS. sa 123/0, rs 123/0, own files -rA 42/0 (test_oa2r1_cold_gate 15), static -rA 38/0 incl. test_format_gate (ruff) and test_round3 D4 (§6) | suite_*_result.txt |
| JRN-720 | PASS. New bundle verify ok (main, bk2, oa1, oa2, 5 tags); forkpack sha256sum -c OK; regenerated series rebuilds `oa2^{tree}` f4c98271c1ac exactly on cd3112c; /root/old_wt3/oa2wt read-only, seal OK; 2.3 GB free (§7) | bundle_verify.txt, rebuild_proof.txt, forkpack_sha_after.txt |
| Q-277 | **0** (Must 0). Stack-changed files not touched by main whose SHA-256 differs between new tag and old bundle commit: bk2 0/25, oa1 0/69, oa2 0/131, oa2-r1 0/220 | tree_proof.json |
| Q-278 | **0 / 0 / ok** (Must 0 / 0 / ok). class-d paths 0; tracked files outside memory/ changed on main 0; /api/health ok | classes.txt |
| Q-279 | **0 failures** (Must 0). No flake came up, so nothing was rerun alone | suite_*_result.txt |

## 2. Git state

| Tag | Tag object | Commit | Older hashes named in the message | Branch |
|---|---|---|---|---|
| phase-release-7 | 296d616 | cd3112c | e82003a (orig); a6bdb26 (fork #1); 95ea52b (fork #3) | main |
| phase-bk2 | 514c719 | 77d429b | c17c937; f77f19e; 4e207ce (tag 6e67061) | bk2 |
| phase-oa1 | c9484f9 | 076e6f7 | f95a751; c38064f; 58f68c0 (tag 4ad7fec) | oa1 |
| phase-oa2 | dbf8d3c | be43177 | aaa9f24; e083069; f624c50 (tag 031c136) | oa2 |
| phase-oa2-r1 | 3b97a34 | 99c8f00 | f025368 (r1 old tip); 4c88561 (tag 7c1e1a2) | oa2 tip |

- Stack (`main..oa2`, old → new): 4e207ce→77d429b, 58f68c0→076e6f7, f624c50→be43177, b3e7838→b593186, 05819a7→c4d709f, 48b80e0→5980ff1, 7face38→d039bcf, 093267a→ed64d31, 7dd0656→75ee48f, b9eadf0→9561585, bfb79f1→5a66f29, f298f87→6031f81, 4c88561→99c8f00.
- Trees: bk2 e0a972207f1c, oa1 428a9709f9c2, oa2 aa034483302d, oa2-r1 f4c98271c1ac (old: a52fb9da1b46, 0dd03ed94ccd, dc098cb8ec32, 8f7060dfac5e; they differ only by the 135 main paths).
- The phase-release-7 message also says cd3112c carries the TF test work + docs and that the app code = R7.
- **`git am --3way`: 0 stops.** All 13 patches applied clean (no 3-way fallback, no conflict). Before applying, the overlap of the 220 stack paths (read from the patches themselves, equal to the old stack_files.txt) with the 135 paths main changed was computed: **0**. So the conflict rule had nothing to resolve, and no test file was changed by both TF and the stack (REQ-1240/1241: nothing to record).
- Worktree: one, `/root/oa2wt` on oa2: `--no-checkout` + sparse `'/*' '!/memory/qa/phase3r/'` + `read-tree -mu HEAD` (89 skip-worktree files), .env copies, `frontend/node_modules` → /app symlink; `git status` clean after the tests. Side effect: `extensions.worktreeConfig=true` in /app/.git/config (git config only).

## 3. Main's app code = Release 7 (JRN-716, REQ-1236, REQ-1246)
Method: scratch bare clone of the 14:04 bundle at /root/gr3/old.git (outside /app; `git bundle verify` ok, bundle_verify_old.txt), cd3112c fetched into it as `refs/new/main` (/app's git was only read), `git diff --name-status 95ea52b refs/new/main`. The full list is `r7_vs_new.txt` / `classes.txt`.

- **(a) TF test files + 2 helpers: 29.** Added: `backend/tests/sample_hosts.py`, `tests/preview_url.py`. Modified 27: backend/e1_tests ×5 (test_d5_hard_guard_gate, test_d6_apex_www_same_site, test_tscheck_3v_storage_files, test_tscheck_b3_session_end, test_tscheck_rc2_host_spoof); backend/tests ×14 (test_b4_backup, test_cors_matcher, test_dr_off, test_first_launch, test_kkt_erp, test_phase3sb, test_phase3sb_review, test_phase_11b, test_phase_1_5, test_phase_8b, test_phase_c_refocus, test_prod_seed, test_publish_hold, test_round3); tests/e2e_3d, e2e_3d1, e2e_3d2, e2e_3t `h.py` ×4; tests/kkt2a explore, explore2, explore3, explore4 ×4. This is exactly TF's rewrite.py file set.
- **(b) memory/: 101** (incl. 1 deleted: `memory/forkpack/oa2wt_uncommitted.diff.gz`, removed by OA2-r1 at 14:08; new phaseDS1/GR2/KA/TF docs, qa/phaseGR2/, doc edits and the fork-#4 host rewrite).
- **(c) historical test reports: 5** — e1_test_reports/iteration_19, 21, 62.json; test_reports/iteration_20, 25.json. Checked: the only change is the fork-#4 host rewrite `owner-pulse--9wex5o8j` → `owner-app-restore--8bh5oyu4`.
- **(d) anything else: 0.** So backend app code, frontend/src, frontend/public, docs/ and every requirements/config file equal old 95ea52b byte for byte.

## 4. Tree proof per tag (JRN-717, Q-277, REQ-1239)
`tree_proof.py` over the 4 tags (new tags fetched into the scratch clone as `refs/newtags/*`):

| Tag | Paths differing new vs old | of which main-changed | unexplained | differing path ≠ cd3112c content | stack paths checked (SHA-256) | mismatches |
|---|---|---|---|---|---|---|
| phase-bk2 | 135 | 135 | 0 | 0 | 25 | 0 |
| phase-oa1 | 135 | 135 | 0 | 0 | 69 | 0 |
| phase-oa2 | 135 | 135 | 0 | 0 | 131 | 0 |
| phase-oa2-r1 | 135 | 135 | 0 | 0 | 220 | 0 |

Every differing path is one of the 135 that main changed after 95ea52b (classes a, b, c), and its content equals cd3112c's. No stack path was touched by main, so no merged content exists. Modes are compared too.

**Old stack_files.txt check:** `diff <(git diff --name-only cd3112c oa2 | sort) <(sort old forkpack/stack_files.txt)` is empty: **STACK OK (220 = 220)**. No difference to explain. (The old bundle's 95ea52b..4c88561 also lists 220.)

## 5. Main untouched (Q-278, JRN-718, REQ-1235)
- main = cd3112c (only HEAD; the GR3 docs commit is added at the end, memory/ only). `git diff cd3112c main -- ':!memory'` empty, `git status --porcelain -- ':!memory'` empty, before and after.
- /api/health `ok`, build cd3112c, on localhost:8001 and the preview URL; /api/openapi.json 200; frontend 200. No supervisor restart.
- main already had uncommitted orchestrator doc edits before GR3 (FORK_GUIDE.md, overview.md, phaseKA/requirement.md, phaseTF/journeys.md, phaseTF/requirement.md, untracked phaseGR3/; list in /root/gr3/main_status_before.txt). GR3 did not change them except FORK_GUIDE §2; they go into the one docs commit with GR3's own docs.

## 6. Tests (Q-279, JRN-719)
Setup = GR2's `suites.sh` (copy here): a **private mongod on overlay** (/var/lib/kkt_lab, removed afterwards) with a mongodump copy of `kkt_oa2_src` named `kkt_gr3_src` (145 bookings), test DB `kkt_gr3_test`, backend on :8091, `-n 1`. The preview Mongo was only read (mongodump of kkt_oa2_src); test_database and the KKT company were never written; port 8095 untouched.

| Run | Files | Result |
|---|---|---|
| sa (standalone) | the 15 files of GR2: test_oa0_docs, test_oa1_owner_app, test_oa2_owner_app_reports, test_oa2r1_cold_gate, test_permission_matrix, test_phase_4, test_mc2_company, test_audit_history, test_no_hardcoded_credentials, test_format_gate, test_openapi_snapshot, test_index_snapshot, test_mc0_scope, test_bk2_numbers, test_round3 | **123 passed, 0 failed** |
| rs (replica set, KKT_TXN_STRICT=1) | same | **123 passed, 0 failed** |
| own, -rA | test_bk2_numbers 3, test_oa0_docs 4, test_oa1_owner_app 6, test_oa2_owner_app_reports 14, **test_oa2r1_cold_gate 15** | **42 passed, 0 failed** |
| static, -rA | test_format_gate 6 (incl. test_backend_ruff_format_clean), test_round3 27 (incl. all 6 D4 cases), test_no_hardcoded_credentials 2, test_openapi_snapshot 2, test_index_snapshot 1 | **38 passed, 0 failed** |

GR2's 3 known failures (format gate + 2 D4) are gone: oa2 now carries TF. No flake came up; nothing was rerun alone.

## 7. Folders, bundles, forkpack, disk, lab DBs (JRN-720)
- **Old /root/oa2wt** (fork-#3 folder): proved without running git inside it (`wt_vs_tree.py`: git blob hash + mode of every file vs `ls-tree -r 4c88561` in the scratch clone): 6,257 tracked paths identical, **0 differ**, 89 missing = the sparse phase3r files only, 6 local extras (backend/.env, frontend/.env, the node_modules symlink, 3 empty pytest lock files `backend/tests/.{load_sensitive,migration,record-sgh-photos}.lock`). Moved to **/root/old_wt3/oa2wt**, `chmod -R a-w`, sealed: `/root/gr/old_wt3_seal.sha256` (6,263 files) + `old_wt3_seal.links` (1 symlink); `cd /root/old_wt3 && sha256sum -c --quiet /root/gr/old_wt3_seal.sha256` OK (also at the end). `git worktree prune` run. /root/old_wt2 seal still OK; it was **not** deleted (disk did not need it).
- **Bundles:** the 14:04 bundle → `/root/gr/kkt_branches_fork3.bundle`. New `/root/gr/kkt_branches.bundle --all`: verify okay, 11 refs = main cd3112c, bk2, oa1, oa2 99c8f00, 5 tags, HEAD, worktrees/oa2wt/HEAD (refreshed once more after the docs commit).
- **Forkpack regenerated on cd3112c:** stack_r7_to_oa2.patch.gz (`format-patch --stdout phase-release-7..oa2 | gzip -9n`, 13 patches), stack_commits.txt (13), stack_files.txt (220), all_commits.txt (14), tags.txt (5), oa2wt_status.txt (clean), SHA256SUMS → `sha256sum -c` OK. oa2_r1_evidence.tar.gz and root_lab_scripts.tar.gz are unchanged. **Rebuild proof:** the new series, `git am --3way` in a throwaway worktree on cd3112c, gave tree f4c98271c1ac… = `oa2^{tree}` (rebuild_proof.txt); the worktree was removed. README got the dated "fork #4 restore: OK" line and the new hashes in the restore commands.
- **Disk (/root = /app disk):** 2,720 MB free at the start; 2,006 MB at the lowest (scratch clone 297 MB + new worktree ~255 MB + new bundle 155 MB); **2,302 MB free at the end** after deleting the scratch clone /root/gr3/old.git (all proofs done; its evidence is here).
- **Lab DBs** in the preview Mongo (lab_dbs.txt): kkt_cx_src 72 MB, kkt_oa2_diag 208 MB, kkt_oa2_src 73 MB, kkt_r5_src 55 MB, kkt_test_migtest 10 MB, kkt_volume 174 MB, plus test_database (preview). GR3 made no DB in the preview Mongo (kkt_gr3_src / kkt_gr3_test lived only in the private overlay mongod and are gone).

## 8. Notes
1. Nothing could not be proven, except the interactive website login of JRN-718: skipped on purpose (it writes a session into test_database); health, openapi and the frontend page were checked instead.
2. Fetching cd3112c into the scratch clone doubled it to 297 MB (no shared history with 95ea52b). It was deleted after the proofs.
3. `extensions.worktreeConfig=true` is in /app/.git/config again (sparse worktree; harmless).
