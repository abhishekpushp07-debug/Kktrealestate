# Phase TF: Fork-proof tests

- Version: phase-tf (tests only; no app code)

## Goal
Every fork rewrites the preview host name inside tracked files. The last 3 forks went flat-ledger-11--18pq6xp9 → hindu-oa2-preview--14w2803g → owner-pulse--9wex5o8j. Each time two things break:
- `test_format_gate::test_backend_ruff_format_clean` fails, because lines change length and ruff wants to re-wrap them;
- `test_round3` D4 fails, because one half of an (erp, host) pair is rewritten and the other is not.

This pocket makes the tests immune to that rewrite, so a fork can never turn a green gate red again. The app's code and behaviour do not change.

Input: `memory/qa/phaseGR2/gr2_report.md` §5 (every file the fork-#3 rewrite touched), plus the 5 already re-wrapped, uncommitted test files on main: test_kkt_erp, test_phase_11b, test_phase_1_5, test_phase_8b, test_phase_c_refocus.

## Decisions (orchestrator)
- **Where the work happens:** on main in /app, as its own commit, tagged `phase-tf`. Tests and test helpers only. Files under backend/ outside `tests/` and `e1_tests/`, frontend/src and docs/ are not touched.
- **One source for the host:**
  - A test that needs the RUNNING preview's address reads it from the environment (`REACT_APP_BACKEND_URL` / `ERP_PUBLIC_URL`, as the app does).
  - A test that needs a SAMPLE preview-style host (for matcher, CORS, publish-hold, prod-seed or D4 logic) takes it from one shared test helper. That helper builds the sample from parts that contain no real preview slug, so no fork rewrite can ever match it (interpreted).
  - The (erp, host) pairs in test_round3 D4 are both derived from that one helper value.
- **Proof by a simulated fork:** in a throwaway copy, rewrite the current slug `owner-pulse--9wex5o8j` in every tracked file into a longer and a shorter fake slug (two runs). Format gate and test_round3 must stay green in both.
- **Historical files are left as they are:** test reports (`test_reports/`, `e1_test_reports/` JSON) and memory/ docs are history, not gates.
- **Order:** TF goes on main before the merges. The stack (bk2/oa1/oa2/ka) carries no host name (checked in GR2), so the merges don't re-introduce one.

## Functional requirements
- REQ-1200 [always] The system shall keep every file outside the test folders byte-identical to 95ea52b during this pocket.
- REQ-1201 [always] Every test that needs the running preview's address shall read it from the environment.
- REQ-1202 [always] Every test that needs a sample preview-style host shall take it from one shared test helper.
- REQ-1203 [always] The shared helper shall build its sample host without containing any real preview slug as a literal (interpreted).
- REQ-1204 [always] Both halves of each test_round3 D4 (erp, host) pair shall be derived from the shared helper value.
- REQ-1205 [event] When the current preview slug is rewritten into a different-length slug in every tracked file, the system shall keep test_format_gate green.
- REQ-1206 [event] When the current preview slug is rewritten into a different-length slug in every tracked file, the system shall keep test_round3 green.
- REQ-1207 [unwanted] If a test still asserts a literal preview slug after this pocket, then the TF check shall list it as a failure.
- REQ-1208 [always] Each changed test shall assert the same behaviour as before the change (same cases, same expected outcomes).

## Quality requirements
```
Q-261  Tag: Gates.ForkProof
       Scale: failing tests in test_format_gate + test_round3 after a simulated fork rewrite (longer slug, shorter slug)
       Meter: throwaway copy, sed over tracked files, pytest; 2 runs
       Must: 0
       Plan: 0
Q-262  Tag: Tests.SameMeaning
       Scale: test cases removed or whose expected outcome changed, across all edited files
       Meter: pytest --collect-only before/after (same node ids); review of diffs
       Must: 0 removed, 0 weakened
       Plan: 0
Q-263  Tag: Main.AppUntouched
       Scale: files changed outside backend/tests, backend/e1_tests, tests/
       Meter: git diff --stat 95ea52b..phase-tf
       Must: 0
       Plan: 0
Q-264  Tag: Suites.Green
       Scale: failures in the full backend suites on main after TF
       Meter: 4 shards × 1 worker, both modes (sa, rs), lab DB copy
       Must: 0, apart from FORK_GUIDE §8 known flakes rerun alone
       Plan: 0
```

## Addendum after fork #4 (2026-12-06 ~18:29 UTC): TF wrap-up
Status before fork #4 (from /root/tf/steps.md):
- Steps 0–2 done: helper and rework.
- JRN-686: quick 167/167.
- JRN-687/688: simulated fork, longer and shorter slug, 167/167 each.
- JRN-689: grep 0.
- JRN-690: ids 1582/562 identical. The pre-TF control reproduces the 3 known failures.
- JRN-692 sa: 1588 passed, 0 failed.
- JRN-692 rs: 1 failed, the §8 flake test_connection_matrix_all_green, NOT yet rerun alone.
- Step 4 (commit, tag, bundle, report) was not done.

Then fork #4 committed the TF files into `cd3112c "post fork init"`, so there is no separate TF commit and 95ea52b no longer exists in /app's git.

Decisions (orchestrator):
- **Where the tag goes:** `phase-tf` goes on cd3112c, the same commit as phase-release-7. If the wrap-up needs a change, it goes in ONE small follow-up commit on main that touches test files only, and the tag goes there. Either way, write it down.
- **New meters for the old 95ea52b checks:** Q-263 and JRN-691 are measured against old 95ea52b in the GR3 scratch clone of the bundle (GR3 JRN-716, class d must be empty). They are not measured with `git diff 95ea52b` in /app. REQ-1200 is read the same way.
- **The real-world fork proof:**
  - The fork-#4 rewrite did happen. It turned the full host `owner-pulse--9wex5o8j.preview.emergentagent.com` into `owner-app-restore--8bh5oyu4.preview.emergentagent.com` in docs, for example FORK_GUIDE line 22.
  - A test file the rewrite touched would now contain the new host. So the proof is: 0 hits of `owner-app-restore`, `8bh5oyu4`, `owner-pulse` or `9wex5o8j` in backend/tests, backend/e1_tests and tests/. The orchestrator saw 0 hits at 18:31 UTC; the builder re-runs and records it.
  - The TF files in cd3112c are also compared with the TF output: the 5 originals are in /root/tf/orig5, and rewrite.py is re-runnable as a dry run. Any difference is listed.
- **Rerun the flake alone:** test_connection_matrix_all_green, in rs mode. If it fails alone, that is a real failure, not a flake; stop and report.
- **e1_tests stay collect-only:** they hit the live preview DB (test_database), so they are not run against it.
- **Report:** `memory/qa/phaseTF/tf_report.md`, with one row per JRN-686…692 and JRN-721…723 and per Q-261…264 and Q-280.

- REQ-1247 [event] When fork #4 has rewritten preview host names in tracked files, the system shall keep every file under backend/tests, backend/e1_tests and tests/ free of any real preview slug.
- REQ-1248 [event] When the TF wrap-up runs, the system shall rerun test_connection_matrix_all_green alone in rs mode with a pass.
- REQ-1249 [unwanted] If the flake test fails when run alone, then the TF wrap-up shall stop and report it as a real failure.
- REQ-1250 [event] When the TF wrap-up passes, the system shall tag phase-tf with a message naming its commit and the proof results.

```
Q-280  Tag: Gates.RealForkProof
       Scale: test files under backend/tests, backend/e1_tests, tests/ that contain a real preview slug or the fork-#4 host after fork #4
       Meter: grep over the 4 slugs + review of cd3112c vs TF output (/root/tf/orig5, rewrite.py dry run)
       Must: 0
       Plan: 0
```
