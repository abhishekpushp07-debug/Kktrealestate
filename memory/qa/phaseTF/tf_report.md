# Phase TF report: fork-proof tests (2026-12-06)

Result: **TF PASSES for every test it touched.** Tag **`phase-tf` = tag object cfbbb7b on cd3112c**, the same commit as phase-release-7. Fork #4 committed the TF files into `cd3112c "post fork init"`, so no follow-up commit was needed.

One test fails, and the fault is **pre-existing, not TF**: `test_connection_matrix_all_green` also fails on the pre-TF R7 tree (§3). It is tracked in pocket CM.

Evidence: `evidence/` (this folder). Logs: /root/tf/ (steps.md; wrap/ = wrap-up; ctl/ = control runs).

## 1. Rows

| Id | Result | Numbers / evidence |
|---|---|---|
| JRN-686 | PASS | Quick run before fork #4 (16 edited files incl. format gate + round3, sa): 167/167. On main after fork #4: test_format_gate + test_round3 rs 33/0, sa 33/0, incl. test_backend_ruff_format_clean and the 6 D4 cases (`evidence/run_{rs,sa}_gates_result.txt`) |
| JRN-687 | PASS | Simulated fork with a LONGER fake slug in a throwaway copy: 167/167. Control on the pre-TF tree: the 3 known failures reproduce (format gate + 2 D4) |
| JRN-688 | PASS | Simulated fork with a SHORTER fake slug: 167/167 |
| JRN-689 | PASS | 0 literal real slugs in backend/tests, backend/e1_tests, tests/ (before fork #4, and again after it, see JRN-721) |
| JRN-690 | PASS | Collect-only node ids: 1582 (tests) + 562 (e1_tests). Before TF, after TF, and after fork #4 (2026-12-06 19:08): sorted lists identical. e1_tests stay collect-only (they hit the live preview DB) |
| JRN-691 | PASS | Measured as the addendum says: GR3 class d = **0**. Old 95ea52b → cd3112c changes only: (a) 29 TF test files + helpers, (b) 101 memory/, (c) 5 test reports with the host rewrite (memory/qa/phaseGR3/gr3_report.md §3). /api/health ok, build cd3112c. No restart: main's code did not change. Login not tried (it writes a session to test_database); accepted deviation, the e2e_tester covers it after the merges |
| JRN-692 | PASS for every TF-touched test | full_sa (4 shards × 1 worker, lab copy kkt_oa2_src): 427+339+472+350 = **1588 passed, 0 failed**. full_rs: 426+339+472+352 = **1589 passed, 1 failed**; the 1 failure is test_connection_matrix_all_green, which is pre-existing (§3) |
| JRN-721 | PASS | 0 hits for each of the 8 slugs (owner-app-restore, 8bh5oyu4, owner-pulse, 9wex5o8j, hindu-oa2-preview, flat-ledger-11, 14w2803g, 18pq6xp9) in the tracked files of the 3 folders. Also 0 in the working tree, except stale untracked gitignored `__pycache__/*.pyc` caches. FORK_GUIDE has `owner-app-restore--8bh5oyu4.preview` twice in cd3112c (4 on main now), so the rewrite ran and skipped the tests. TF files vs TF output: §2 |
| JRN-722 | Matrix FAILED alone → stopped (REQ-1249); then cleared by the control | Matrix test alone on main: rs FAIL, rs PASS, sa FAIL. format_gate + round3: 33/0 in both modes. Control A (§3): the pre-TF tree fails too, with the same signature |
| JRN-723 | PASS | `git tag` lists phase-tf (cfbbb7b → cd3112c); this report |
| Q-261 Gates.ForkProof | **0** (Must 0) | Simulated fork, longer + shorter slug: 0 failures each. The real fork #4 is the third proof: the gates are green on main |
| Q-262 Tests.SameMeaning | **0 removed / 0 weakened** (Must 0) | Same 1582/562 node ids; diffs reviewed at TF step 2; the dry run (§2) shows only host-construction and import changes |
| Q-263 Main.AppUntouched | **0** (Must 0) | GR3 class d = 0 (files outside the 3 test folders, memory/ and the historical reports) |
| Q-264 Suites.Green | **Met for every TF-touched test.** The one failure is outside TF and pre-existing | sa 1588/0; rs 1589/1, the 1 = test_connection_matrix_all_green. It is NOT a "passes alone" §8 flake: alone on main it failed 6 times in 9 runs, and on the pre-TF tree 2 times in 6 (§3) |
| Q-280 Gates.RealForkProof | **0** (Must 0) | grep 0 for all 8 slugs; cd3112c = TF output except 2 accepted hand fix-ups (§2) |

## 2. TF files in cd3112c vs the TF output (JRN-721, Q-280)
Method:
- Input = the pre-TF contents. 22 files come from old 95ea52b, read from a scratch bare clone of `/root/gr/kkt_branches_fork3.bundle` outside /app (deleted afterwards). The 5 re-wrapped files come from `/root/tf/orig5/`.
- Then `rewrite.py` ran as a dry run on that copy (`evidence/rewrite_dry.py`, only the base path changed).
- Then, on a full copy of cd3112c's backend: `ruff check --select I --fix` (3 fixed, as the TF log says) and `ruff format` (all clean).

Result (`evidence/cmp_final.txt`, `evidence/diff_final.txt`):

| Files | Count |
|---|---|
| Reworked files byte-identical to cd3112c | 25 of 27 |
| Differ by import placement only (hand fix-ups, **accepted**) | 2 |
| New helpers (no pre-TF version) | 2: backend/tests/sample_hosts.py, tests/preview_url.py |

1. `backend/tests/test_round3.py`: rewrite.py's "after the last import" rule put `from tests.sample_hosts import …` inside the NONHOLDER subprocess code string. TF moved it to module level (line 20), as /root/tf/steps.md says.
2. `backend/tests/test_first_launch.py`: the same rule put the import inside the CASE subprocess string. TF added a module-level `from tests.sample_hosts import PREVIEW_URL` (line 11), because module-level code uses it; the copy inside the string stays.

No host literal, test case or expected value differs.

## 3. test_connection_matrix_all_green: control A (pre-existing, not TF)
Setup:
- Each run: the test ALONE (`tests/test_connection_matrix.py::test_connection_matrix_all_green`, -n 1) on the private overlay mongod, a fresh mongodump copy of kkt_oa2_src each time, port 8091.
- Pre-TF tree = old 95ea52b, as a worktree of a scratch bare clone of the fork-#3 bundle (deleted afterwards). Main tree = /app.
- Runs were interleaved: pre-rs, main-rs, pre-sa, main-sa, ×3. After each main run, memory/qa/phase2/connection_matrix.md was restored with `git checkout` (outputs kept in /root/tf/ctl/*/).

| Run | Pre-TF 95ea52b | Main (cd3112c test files) |
|---|---|---|
| 1 rs | pass | FAIL: stage complete → bills × home_widgets: bookings 95→96, agreement +₹42 L |
| 1 sa | pass | FAIL: same cell, same numbers |
| 2 rs | pass | pass |
| 2 sa | FAIL: agreement revision × home_widgets: bookings 98→99, agreement 63509400000→63929400000 (+₹42 L) | FAIL: stage complete, same numbers |
| 3 rs | pass | pass |
| 3 sa | FAIL: stage complete → bills × home_widgets: bookings 95→96, agreement +₹42 L | FAIL: stage complete, same numbers |
| **Total** | **2 of 6 failed** (rs 0/3, sa 2/3) | **4 of 6 failed** (rs 1/3, sa 3/3) |

Earlier alone runs on main (wrap-up, before the control): rs FAIL, rs PASS, sa FAIL, all at "stage complete", same numbers. full_rs before fork #4 had the same signature at "payment UPI".

Why this counts as pre-existing (decision B):
- **Same signature on both trees:** one extra booking (+₹42 L) on the Home surfaces. In 5 of the 6 failures it is the same cell with identical numbers on both trees.
- **Same code on both trees:** the test, `tools/connection_matrix.py`, `conftest.py` and the run's whole import closure are byte-identical in both trees (story_anchors, flat_claims, test_home_bundle, tools/fake_storage, fake_supabase, story_logic_check, lab/sitepe_standin; see `evidence/import_closure_same.txt`).
- **The TF files are not involved:** on disk, the two backend folders differ only by the 20 TF backend files. No file outside TF's own set imports sample_hosts or preview_url.
- **The gap is small:** 2 runs per 6, about 1 per mode. Fisher's exact test gives p ≈ 0.57, so this is noise, not "clearly more often".

My reading for pocket CM (not checked): the baseline `_settled` read (2 equal reads 3.5 s apart, 30 s cap) can happen before the Home read models include the setup's own fresh booking. That one booking then shows up as a change caused by the action. Standalone mode hits it more often than replica-set mode. Nothing was changed in the test, the tool or the app.

## 4. Git, durable copies, disk
- `phase-tf` = cfbbb7b → cd3112c. The message names the commit, the proof numbers, Q-264 met for every TF-touched test, the control counts and pocket CM.
- forkpack: tags.txt now lists 6 tags; SHA256SUMS refreshed; `sha256sum -c` OK. A dated README line was added. The patch series phase-release-7..oa2 is unchanged, so it was not regenerated.
- `/root/gr/kkt_branches.bundle --all` was refreshed after the docs commit and verified.
- Lab: only the private overlay mongod (/var/lib/kkt_lab, removed after each run). test_database and KKT were never written; port 8095 untouched; 1 worker.
- Disk: 2.3 GB free at the end. Both scratch clones and the pre-TF worktree were deleted.
