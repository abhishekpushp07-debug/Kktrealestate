# Phase GR5: put the full git history back after fork #6, plus the post-fork chores (2026-12-18 ~20:30 UTC)

- Version: phase-gr5 (git + docs + environment chores; no app-code change; no preview-DB write except the normal backend restart in part B)
- Builder: web_app_dev (a NEW instance: the old one was stuck in the previous job). Runs before anything else in this job. Next after it: MEM1 → release 12.2.2, then R12b-K (phaseR12bK/).
- Method: exactly phaseGR4 (read phaseGR4/requirement.md + journeys.md and memory/qa/phaseGR4/gr4_report.md first; it worked on fork #5).

## Goal
Fork #6 re-created /app's git again. At 20:27:03 UTC the platform made main ONE commit, `2019553 "post fork init"` (full 201955347102f3104956dc7758da8610fe2195b5), with no branches and no tags. The working tree, /root, the Mongo data and `/app/memory/test_credentials.md` survived. This pocket brings back every branch and tag, joins main's history to the old line without changing a single file, rebuilds the lost `mem1` branch from its folder, copies the /root lab runners into the forkpack (FK6 step 1, which could not run before the fork), brings the environment back (Expo, memwatch), refreshes the off-box backup, and (part B, after the owner saves the key card) restores preview storage.

## Facts the orchestrator checked (read-only, 20:26–20:40 UTC)
- Before the init (20:26), /app still had the old repo: main `d2eb0cf2` ("Auto-generated changes") → `f667bb6e` ("Auto-generated changes") → `7bc905e5` (release 12.2.1 note); 205 refs; branch `mem1` = `8c1a18c6`. After 20:27 these objects are gone from /app (`git cat-file -t 8c1a18c6` fails).
- `/root/gr/kkt_branches.bundle` (08:50 UTC, 243 MB, "is okay") lists 206 lines: `HEAD` (7bc905e5), 82 `refs/heads/*` (main = 7bc905e5), 122 `refs/tags/*` (newest release tag `phase-release-12.2.1` → 7bc905e5), and one pseudo-ref `worktrees/cnt1wt/HEAD`. So **203 refs other than main** (81 branches + 122 tags). It matches off-box stamp `20261218T085040Z` (check its `ref_count` with `restore-check`).
- Lost and NOT in the bundle: `f667bb6e`, `d2eb0cf2` (platform auto-commits of tester files, e1_test_reports/iteration_89–91, memory/mobile/*, and docs; their files are in the working tree) and `mem1` = `8c1a18c6`.
- `/root/mem1wt` (418 MB) has a dead `.git` pointer (`gitdir: /app/.git/worktrees/mem1wt`, gone). Versus main, its MEM1 change is `backend/tests/test_ci_build.py` (strip inherited build settings with an INHERITED set; `_deploy_defaults()` reads build.js's own defaults; `_assert_deploy_defaults()` asserts GENERATE_SOURCEMAP=false, INLINE_RUNTIME_CHUNK=false, PUBLIC_URL=/, NODE_OPTIONS=--max-old-space-size=2048, the `[build] PUBLIC_URL=… REACT_APP_BASE_PATH=…` line, no .map files, `src="/static/js/` in index.html) plus possible memory/ doc edits. build.js is NOT changed.
- Preview: web `https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com` → 200; `/api/openapi.json` → 200; Expo `https://kkt-erp-fork--2bt8g00f.expo.preview.emergentagent.com` → **502**; env_slug **`kkt-erp-fork--2bt8g00f`**. `/api/health` → 12.2.1, transaction_mode ordered-writes+compensation. Disk: 3.6 GB free. cgroup memory ~1.9 GB.
- `ERP_PUBLIC_URL` (backend) test slot was last saved 2026-12-17 07:01 UTC and still points at the OLD host `kkt-realty--40ju7ct1`; `{new host}/api/health/host-proof` → `{"ok":false}`. So preview storage (every `sb:` object) is expected OFF until the owner saves the new value in the secure card.

## Decisions (orchestrator)
- **Refs (as GR4):** fetch every bundle ref into /app at the exact SHA it lists (tag objects stay the same objects). Never create `refs/heads/main` from the bundle; skip `HEAD` and `worktrees/*`.
- **Join without changing a file:** on main (2019553, or the newest HEAD if the platform auto-commits meanwhile; record it), `git merge -s ours --no-ff --allow-unrelated-histories 7bc905e5` with the message "GR5: join the fork-#6 init (2019553, tree of 7bc905e5 + f667bb6e/d2eb0cf2 tester files + host rewrite + docs) to the old line 7bc905e5". Tag it `phase-gr5` (message names 2019553 and 7bc905e5).
- **Before the join, prove the tree is clean:** in a scratch bare clone, `git diff 7bc905e5 2019553` classified by kind. Allowed: tester files (`backend/e1_tests/`, `e1_test_reports/`, `test_reports/`), memory/ docs, the fork's host rewrite, mobile/qa evidence. Any app-code path (backend outside its test folders, frontend/src, frontend/public, frontend/scripts, mobile app source, requirements and config files) → STOP and report to the orchestrator; do not join.
- **mem1 rebuild:**
  - Never run git inside the dead folder.
  - `git archive 7bc905e5` to a scratch dir and `diff -r` it against `/root/mem1wt` (skip node_modules, .env, caches, build outputs). List every differing path in the report and save the differing files to `/root/gr5/mem1wt_uncommitted/`.
  - Paths that match the working tree of main (the f667bb6e/d2eb0cf2 tester files and docs) are not MEM1; leave them out of the branch.
  - Create branch `mem1` from the new main (phase-gr5) and commit ONLY the MEM1 content from the folder (backend/tests/test_ci_build.py + any MEM1 memory/ doc) by pathspec, copied byte-for-byte (never a hand edit). Message: "MEM1 (rebuilt after fork #6 from /root/mem1wt; was 8c1a18c6): the CI build test uses build.js's own defaults, as the deploy does".
  - Move the dead folder to `/root/old_wt6/mem1wt`, read-only; `git worktree prune`; make a fresh `/root/mem1wt` on mem1 (same sparse rule, .env copies and node_modules link as HANDOFF_builder_lab §0). Delete the old folder only if the disk forces it, after the report lists its files.
- **Forkpack (FK6 step 1):** copy the text lab runners into `memory/forkpack/root/`: `/root/*.sh`, `/root/ka/*.sh` + `*.py`, `/root/memwatch.sh`, every `/root/HANDOFF_*.md`. Scan each for secrets first (keys, passwords, tokens, connection strings with credentials); skip any file holding one and list it. Refresh `tags.txt`, `branches.txt` + SHA256SUMS and add a dated "fork #6 restore: OK" line to its README.
- **Environment:** run `bash /app/backend/tools/merge_check.sh` (Expo back; SERVED == FRESH; FRONTEND == HEAD). Restart `/root/memwatch.sh` (every 10 s → `/root/memwatch.log`). Confirm `/app/memory/test_credentials.md` is present and still gitignored (never commit it).
- **Durable copies, with the OB2 tool only:** `python -m tools.offbox_backup upload` (rebuilds the local bundle from `--all`), then `restore-check`. Keep the 08:50 bundle as `/root/gr/kkt_branches_fork6_pre.bundle` until the new stamp's restore-check passes.
- **Docs:** the builder updates FORK_GUIDE §2 (git facts, preview URL, env_slug) and HANDOFF_builder_lab §0, writes `memory/qa/phaseGR5/gr5_report.md`, and commits memory/ only, by pathspec, on main (include `memory/product/phaseGR5/` and the forkpack). The orchestrator owns FORK_START_HERE.md and the top of FORK_GUIDE.md.
- **Part B (starts only when the orchestrator says the owner saved the card):** restart the backend once, wait for startup done, then run `pph1_probe.py`. Report: `{new host}/api/health/host-proof` result, storage state in health, and the probe's media status codes.
- Out of scope: any app-code or test change other than committing the existing MEM1 file to the rebuilt branch; MEM1's runs and release 12.2.2 (next pocket); touching the ERP_PUBLIC_URL value or any .env line.

## Functional requirements
- REQ-1757 [always] The restore shall keep every file outside memory/ on main byte-identical to 2019553.
- REQ-1758 [event] When the restore runs, the system shall recreate all 203 bundle refs other than main at the SHA the bundle lists.
- REQ-1759 [unwanted] If `git diff 7bc905e5 2019553` holds an app-code path, then the restore shall stop before the join and report the paths.
- REQ-1760 [event] When the refs exist, the system shall make main a merge commit whose first parent is 2019553 and whose second parent is 7bc905e5.
- REQ-1761 [unwanted] If the merge commit's tree differs from 2019553's tree, then the restore shall reset main to 2019553 and report the pocket as failed.
- REQ-1762 [event] When main is joined, the system shall tag the merge commit phase-gr5.
- REQ-1763 [event] When the dead mem1 folder is examined, the system shall copy every file that differs from 7bc905e5's tree into /root/gr5/mem1wt_uncommitted/.
- REQ-1764 [event] When phase-gr5 exists, the system shall create branch mem1 holding only the MEM1 files copied byte-for-byte from /root/mem1wt.
- REQ-1765 [event] When the forkpack is refreshed, the system shall copy every secret-free lab runner from /root into memory/forkpack/root/.
- REQ-1766 [unwanted] If a lab runner holds a secret, then the system shall skip that file and name it in the report.
- REQ-1767 [event] When the docs are committed, the system shall upload a new off-box stamp with the OB2 tool.
- REQ-1768 [unwanted] If the new stamp's restore-check reports a missing or bad ref, then the restore shall keep the 08:50 bundle and report the pocket as failed.
- REQ-1769 [always] The restore shall leave /api/health at version 12.2.1 with the web preview, /api/openapi.json and the Expo preview answering 200.
- REQ-1770 [event] When the owner has saved the new ERP_PUBLIC_URL test value, the system shall answer `{new host}/api/health/host-proof` with ok true after one backend restart.
- REQ-1771 [unwanted] If host-proof is still not ok after the restart, then the builder shall report the probe output without editing any key or .env line.

## Quality requirements
```
Q-1686  Tag: Integrity.Refs
        Scale: refs (other than main) whose SHA in /app differs from the 08:50 bundle's list-heads, plus bundle refs missing from /app
        Meter: script comparing `git for-each-ref` in /app with `git bundle list-heads`; once
        Must: 0
        Plan: 0
Q-1687  Tag: Main.Untouched
        Scale: paths changed by `git diff 2019553 main -- . ':!memory'`; app-code paths in `git diff 7bc905e5 2019553`
        Meter: git diff; once
        Must: 0 / 0
        Plan: 0 / 0
Q-1688  Tag: Work.NotLost
        Scale: files in the dead /root/mem1wt that differ from 7bc905e5 and are neither saved in /root/gr5/mem1wt_uncommitted/ nor named in the report
        Meter: diff -rq between the archive export and the old folder; once
        Must: 0
        Plan: 0
Q-1689  Tag: Backup.Restorable
        Scale: refs_missing + sha_bad in the new stamp's restore-check; ref_count = local refs
        Meter: python -m tools.offbox_backup restore-check; once
        Must: 0, counts equal
        Plan: 0, counts equal
Q-1690  Tag: Secrets.NotInGit
        Scale: secret hits in the forkpack files committed by this pocket
        Meter: the repo's secret scan over memory/forkpack/root/; once
        Must: 0
        Plan: 0
Q-1691  Tag: Media.Available (part B)
        Scale: pph1_probe media objects answering non-200 on the new preview host
        Meter: pph1_probe.py after the restart; once
        Must: 0
        Plan: 0
```
