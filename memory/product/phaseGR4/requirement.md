# Phase GR4: put the full git history back after fork #5 (2026-12-16 ~11:24 UTC)

- Version: phase-gr4 (git + docs only; no app file, no preview-DB write, no service restart)
- Builder: web_app_dev. Runs before anything else in this job. Next after it: the P14 L1 gate (phaseBKALIFE).

## Goal
Fork #5 re-created /app's git again. Main is now ONE commit, `f888570 "post fork init"`, with no branches and no tags. The working tree, /root, the Mongo data and `/app/memory/test_credentials.md` survived. This pocket brings back every branch and tag, joins main's history to the old line without changing a single file, repairs the bkal1 worktree, and refreshes the off-box backup, so the P14 L1 gate can start on a normal repo.

## Facts the orchestrator checked (read-only, 11:25–11:35 UTC)
- `/root/gr/kkt_branches.bundle` (written 11:04 UTC, 233 MB) lists 168 heads: main `81dbceb`, bkal1 `f7027f0`, every tag up to `phase-release-12.0.4`, and one pseudo-ref `worktrees/bkal1wt/HEAD`. 168 lines − the `HEAD` line − the pseudo-ref = **166 refs including main = 165 (other than main)**; 166 is the `ref_count` of the off-box stamp `20261216T110506Z` (main included). (Corrected by GR4: the first text said 166 other than main.)
- `git diff 81dbceb f888570` (in a scratch bare clone, `/root/scratch_gr4/b.git`) = 76 paths, all of these kinds: tester files (`backend/e1_tests/test_tscheck_bks1_order.py`, `test_tscheck_prs1_price.py`), `e1_test_reports/`, `test_reports/`, `memory/` (docs + the fork's host rewrite), `mobile/qa/apbl/r1_q1610_app.json`. **No app code.** 0 preview-slug hits in `backend/tests`, `backend/e1_tests`, `tests/`.
- Preview: `https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com`, env_slug **`kkt-realty--40ju7ct1`**; Expo `https://kkt-realty--40ju7ct1.expo.preview.emergentagent.com` → 200 (title "Hindu"). `/api/health` → 12.0.4, build f888570. `/api/openapi.json` 200. /app has 3.9 GB free.
- `/root/bkal1wt` (419 MB) has a dead `.git` pointer (`/app/.git/worktrees/bkal1wt` is gone). Its draft report `memory/qa/phaseBKALIFE/bkal1_report.md` was edited at 08:29 UTC, possibly after the f7027f0 commit.

## Decisions (orchestrator)
- **Fetch the bundle into /app this time.** GR3's "never fetch the bundle into /app" was right when the bundle held a dead line. Here the bundle IS the live line (every release since fork #4), and the forkpack README says "if it survived, prefer `git fetch` from it". Old tags must stay reachable from main so every later gate can `git diff phase-release-12.0.4 main`.
- **Join the two histories without changing a file:** on main (f888570), `git merge -s ours --no-ff --allow-unrelated-histories 81dbceb` with the message "GR4: join the fork-#5 init (f888570, tree of 81dbceb + host rewrite + docs) to the old line 81dbceb". The tree stays f888570's tree. Main stays a fast-forward of the platform's f888570, and old main is its 2nd parent.
  - If the platform auto-commits on main while you work, base the merge on the newest HEAD and record it.
- **Refs:** create every branch and tag from the bundle at the exact SHA it lists (tag objects stay the same objects). Never create `refs/heads/main` from the bundle, and skip `worktrees/*`. Tag the merge commit `phase-gr4` (message names f888570 and 81dbceb).
- **The bkal1 worktree:**
  - Never run git inside the dead folder.
  - Export bkal1's tree (`git archive f7027f0`) to a scratch dir and `diff -r` it against `/root/bkal1wt` (skip node_modules, .env, caches). Save every differing file to `/root/gr4/bkal1wt_uncommitted/` and list it in the report.
  - Move the dead folder to `/root/old_wt5/bkal1wt`, read-only. Then `git worktree prune` and make a fresh `/root/bkal1wt` on bkal1 (same sparse rule, .env copies and node_modules link as HANDOFF_builder_lab §0).
  - Delete `/root/old_wt5/bkal1wt` only if the disk forces it, and only after the report lists its uncommitted files.
- **Durable copies, with the OB2 tool only (never upload by hand):** `python -m tools.offbox_backup upload` (it rebuilds the bundle from `--all`, because main moved), then `restore-check`. Keep the 11:04 bundle as `/root/gr/kkt_branches_fork5_pre.bundle` until the new stamp's restore-check passes.
- **Forkpack:** refresh `tags.txt` and `branches.txt` + SHA256SUMS, and add a dated "fork #5 restore: OK" line to its README. The rebuild patch is not regenerated: no file outside memory/ changed.
- **Docs:** the builder updates FORK_GUIDE §2 (git facts, preview URL, env_slug) and HANDOFF_builder_lab §0, and writes `memory/qa/phaseGR4/gr4_report.md`. The orchestrator owns FORK_START_HERE.md and the top of FORK_GUIDE.md. Commit the docs on main (memory/ only, by pathspec), including `memory/product/phaseGR4/`.
- Out of scope: any code, test or app change; the e1_tests version check (that file belongs to the tester); the L1 gate itself.

## Functional requirements
- REQ-1713 [always] The restore shall keep every file outside memory/ on main byte-identical to f888570.
- REQ-1714 [event] When the restore runs, the system shall recreate all 165 (other than main) bundle refs at the SHA the bundle lists.
- REQ-1715 [event] When the refs exist, the system shall make main a merge commit whose first parent is f888570 and whose second parent is 81dbceb.
- REQ-1716 [unwanted] If the merge commit's tree differs from f888570's tree, then the restore shall reset main to f888570 and report the pocket as failed.
- REQ-1717 [event] When main is joined, the system shall tag the merge commit phase-gr4.
- REQ-1718 [event] When the dead bkal1 worktree is examined, the system shall copy every file that differs from f7027f0's tree into /root/gr4/bkal1wt_uncommitted/.
- REQ-1719 [event] When the old folder is archived, the system shall create a fresh /root/bkal1wt on branch bkal1.
- REQ-1720 [event] When phase-gr4 is tagged, the system shall upload a new off-box stamp with the OB2 tool.
- REQ-1721 [unwanted] If the new stamp's restore-check reports a missing or bad ref, then the restore shall keep the old 11:04 bundle and report the pocket as failed.
- REQ-1722 [always] The restore shall leave /api/health at version 12.0.4 with the web and Expo previews answering 200.

## Quality requirements
```
Q-1662  Tag: Integrity.Refs
        Scale: refs (other than main) whose SHA in /app differs from the 11:04 bundle's list-heads, plus refs in the bundle missing from /app
        Meter: script comparing `git for-each-ref` in /app with `git bundle list-heads`; once
        Must: 0
        Plan: 0
Q-1663  Tag: Main.Untouched
        Scale: paths changed by `git diff f888570 main -- . ':!memory'`; class-(d) paths (app code) in `git diff 81dbceb f888570`
        Meter: git diff; once
        Must: 0 / 0
        Plan: 0 / 0
Q-1664  Tag: Backup.Restorable
        Scale: refs_missing + sha_bad in the new stamp's restore-check; ref_count = local refs
        Meter: python -m tools.offbox_backup restore-check; once
        Must: 0, counts equal
        Plan: 0, counts equal
Q-1665  Tag: Work.NotLost
        Scale: files in the dead /root/bkal1wt that differ from f7027f0 and are not saved in /root/gr4/bkal1wt_uncommitted/
        Meter: diff -rq between the archive export and the old folder; once
        Must: 0
        Plan: 0
```
