# Phase GR: Restore the unmerged code branches after the fork

- Version: phase-gr (tooling only; no app change on main)

## Goal
The fork rebuilt /app's git from scratch at 2026-12-05 16:56 UTC: main now has a single commit `a6bdb26 "post fork init"`, and all old history, branches (bk2, oa1, oa2, …) and tags (phase-release-1…7, phase-bk2, phase-oa1, phase-oa2, …) are gone. The code is NOT lost: the finished, gated work still sits as plain files in /root/bk2wt, /root/oa1wt and /root/oa2wt, whose `.git` pointers are now dead. This pocket puts that work back into /app's git as branches and tags, byte for byte, without touching main's app code, so OA2-r1 and the Release-8 merges can continue exactly as planned in FORK_GUIDE.md §4.

## Decisions (orchestrator)
- **Base:** main `a6bdb26` = the Release 7 code (e82003a) plus the auto-committed docs, test reports and e1_tests (FORK_GUIDE §2). Tag it `phase-release-7`, with the old hash in the tag message.
- **The delta of each pocket is taken from its parent tree, never guessed:**
  - bk2 = R7 → /root/bk2wt. R7 is no longer a separate tree, so use /app's tracked files outside `memory/`, `backend/e1_tests/`, `test_reports/`, `e1_test_reports/` as the R7 side (those paths got later auto-commits). Inside those paths: files only in the worktree are added; a file that differs is kept at main's version unless the worktree copy is a pocket edit (the worktree copy differs from /root/cxwt's older copy too). Each such case is listed in the restore report.
  - oa1 = /root/bk2wt → /root/oa1wt (exact, both trees are pristine).
  - oa2 = /root/oa1wt → /root/oa2wt (exact).
  - Additions, edits AND deletions are carried. Ignored files (`.env`, node_modules, caches, builds, `__pycache__`) are never carried.
- **Stacking:** bk2 from phase-release-7; oa1 from phase-bk2; oa2 from phase-oa1 (same order as before). One commit per branch, message naming the old tip (c17c937, f95a751, aaa9f24) and the source folder.
- **Tags:** phase-release-7, phase-bk2, phase-oa1, phase-oa2 (new hashes; old hashes in the tag messages).
- **Old folders:** /root/bk2wt, /root/oa1wt, /root/oa2wt are moved to /root/old_wt/ and kept read-only as the archive until Release 8 is published. New worktrees are made at the same /root paths from the restored branches (with .env copies and the node_modules symlink, as HANDOFF_builder_lab §0).
- **Durable copy:** a `git bundle` of all branches and tags at /root/gr/kkt_branches.bundle, refreshed after every later tag.
- **Disk:** keep ≥ 1.5 GB free on /app and /root (DISK_LOW breaks PDF/Excel tests). Delete only caches you created.
- **Docs:** update FORK_GUIDE.md §2/§4/§8 and HANDOFF_builder_lab.md: "a fork re-creates /app/.git with one commit; only the working tree and /root survive; merge or bundle unmerged branches before any fork".

## Functional requirements
- REQ-1171 [always] The system shall keep every app-code file on main byte-identical to a6bdb26 during this pocket.
- REQ-1172 [event] When the restore runs, the system shall create branch `bk2` whose tracked files equal /root/bk2wt's tracked-type files.
- REQ-1173 [event] When the restore runs, the system shall create branch `oa1` whose tracked files equal /root/oa1wt's tracked-type files.
- REQ-1174 [event] When the restore runs, the system shall create branch `oa2` whose tracked files equal /root/oa2wt's tracked-type files.
- REQ-1175 [event] When the branches exist, the system shall create the tags phase-release-7, phase-bk2, phase-oa1 and phase-oa2, each message naming the old hash.
- REQ-1176 [unwanted] If any file differs between a restored branch and its source folder, then the restore shall stop and list the file.
- REQ-1177 [always] Every restored branch shall keep main's version of the docs, tester files and test reports written after the branches were cut (interpreted).
- REQ-1178 [always] The old worktree folders shall stay unchanged in /root/old_wt/ until Release 8 is published.
- REQ-1179 [event] When the tags are made, the system shall write /root/gr/kkt_branches.bundle holding all four tags.

## Quality requirements
```
Q-249  Tag: Integrity.Restore
       Scale: files whose SHA-256 differs between a restored branch and its source folder (tracked-type files)
       Meter: manifest script over every file, 3 branches
       Must: 0
       Plan: 0
Q-250  Tag: Main.Untouched
       Scale: app-code files changed on main; /api/health build vs main HEAD
       Meter: git diff a6bdb26 -- backend frontend docs (excluding e1_tests); curl /api/health
       Must: 0 files; health ok
       Plan: 0
Q-251  Tag: Restore.Works
       Scale: failures in each pocket's own tests on its restored branch (BK2, OA1, OA2 suites + test_oa0_docs + static gates)
       Meter: pytest on a lab DB, never test_database, ≤ 4 workers
       Must: 0 (known flakes listed in FORK_GUIDE §8 excepted, rerun alone)
       Plan: 0
```
