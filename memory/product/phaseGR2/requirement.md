# Phase GR2: Restore the unmerged stack after fork #3

- Version: phase-gr2 (tooling only; no app change on main)

## Goal
Fork #3 (2026-12-06 ~12:53 UTC) re-created /app's git again. Main is now one commit, `95ea52b "post fork init"`, with no branches and no tags. The preview was renamed to `owner-pulse--9wex5o8j`, and the fork rewrote `hindu-oa2-preview--14w2803g` into `owner-pulse--9wex5o8j` in tracked test files again (about 25 files under backend/tests, backend/e1_tests and tests/).

The work is NOT lost:
- `/app/memory/forkpack/` passes `sha256sum -c`. It holds the 11-commit patch series phase-release-7..oa2, the uncommitted lab edit and the r1 evidence.
- /root survived too: /root/bk2wt, oa1wt and oa2wt (fork #2 folders, with dead `.git` pointers), /root/old_wt (fork #1 archive), and /root/gr/kkt_branches.bundle (verify ok).
- Lab DBs survived in Mongo: kkt_r5_src, kkt_volume, kkt_oa2_src, kkt_cx_src, kkt_r1_vol, kkt_oa2_diag. /var/lib/kkt_lab was wiped.
- The stack patch carries no preview host name, so it applies cleanly regardless of the rewrite.

This pocket puts bk2, oa1 and oa2 (+ the r1 commits) back into /app's git as branches and tags, byte for byte, without touching main. OA2-r1 can then finish (FORK_GUIDE §4b-r1).

## Decisions (orchestrator)
- **Base and first tag:**
  - main `95ea52b` = Release 7 code, plus the auto-committed fork-#2 docs, plus the fork-#3 host rewrite.
  - Tag it `phase-release-7`. The tag message names e82003a (original) and a6bdb26 (fork #1).
- **Method:** the commands in `/app/memory/forkpack/README.md`. Apply the series with `git am --3way` onto 95ea52b: 0001 → bk2, 0002 → oa1, 0003 → oa2, 0004…0011 → the r1 commits on oa2.
  - Tags: phase-bk2, phase-oa1, phase-oa2 (on the 0003 commit). Each message names both older hashes.
  - Do NOT tag phase-oa2-r1. That is OA2-r1's job.
- **One worktree is enough:** /root/oa2wt on branch oa2. bk2/oa1 worktrees are made later only if a gate needs them.
  - Use a sparse checkout that skips `memory/qa/phase3r/`.
  - Add the .env copies and the node_modules symlink (HANDOFF_builder_lab §0).
  - Then re-apply `oa2wt_uncommitted.diff.gz` (leave it uncommitted; OA2-r1 commits it) and extract `oa2_r1_evidence.tar.gz`.
- **Old folders:** move /root/bk2wt, /root/oa1wt and /root/oa2wt to `/root/old_wt2/` first, make them read-only and seal them (`/root/gr/old_wt2_seal.sha256`). Keep them until Release 8 is published. Never run git inside them.
- **Disk:** keep ≥ 1.5 GB free on the shared /app–/root disk (1.8 GB free at start).
  - If needed, delete `/root/old_wt` (the fork-#1 archive). It is superseded by old_wt2 and the bundles, so do this only after the GR2 checks pass.
  - Rename the old bundle to `/root/gr/kkt_branches_fork2.bundle`. Delete it only if disk forces it.
- **Durable copies:**
  - Write a new `/root/gr/kkt_branches.bundle --all`.
  - Leave forkpack as is; OA2-r1 refreshes it.
  - Add a dated "fork #3 restore: OK" line to forkpack/README.md.
- **Docs:**
  - Builder: update FORK_GUIDE §2 git table + preview URL, and HANDOFF_builder_lab §0 table with the new hashes. Write `memory/qa/phaseGR2/gr2_report.md`.
  - Orchestrator: owns START HERE and §12.

## Functional requirements
- REQ-1190 [always] The system shall keep every tracked file on main byte-identical to 95ea52b during this pocket.
- REQ-1191 [event] When the restore runs, the system shall create branches bk2, oa1 and oa2 stacked on 95ea52b in that order.
- REQ-1192 [event] When the restore runs, the system shall make branch oa2's changed-file list versus 95ea52b equal `forkpack/stack_files.txt`.
- REQ-1193 [event] When the restore runs, the system shall make every file the stack changes byte-identical to the same file in /root/old_wt2/oa2wt.
- REQ-1194 [unwanted] If `git am --3way` stops on a conflict, then the restore shall record the file and the resolution in gr2_report.md.
- REQ-1195 [event] When the branches exist, the system shall create the tags phase-release-7, phase-bk2, phase-oa1 and phase-oa2, each message naming its older hashes.
- REQ-1196 [event] When the oa2 worktree is made, the system shall carry the uncommitted lab edit as uncommitted.
- REQ-1197 [event] When the oa2 worktree is made, the system shall carry the r1 evidence folder as untracked.
- REQ-1198 [event] When the tags are made, the system shall write /root/gr/kkt_branches.bundle holding main, bk2, oa1, oa2 and the 4 tags.
- REQ-1199 [always] The restore report shall list every tracked file whose content differs between main 95ea52b and the fork-#2 folders only by the fork-#3 host rewrite (input for the TF pocket).

## Quality requirements
```
Q-258  Tag: Integrity.Restore
       Scale: stack-changed files whose SHA-256 differs between branch oa2 and /root/old_wt2/oa2wt (lab edit + evidence included)
       Meter: manifest script over the 135 stack files + the lab edit + the r1 evidence
       Must: 0
       Plan: 0
Q-259  Tag: Main.Untouched
       Scale: tracked files changed on main vs 95ea52b; /api/health build
       Meter: git diff 95ea52b; git status; curl localhost:8001/api/health
       Must: 0 files; health ok, build 95ea52b
       Plan: 0
Q-260  Tag: Restore.Works
       Scale: failures in the stack's own tests on branch oa2 (BK2 numbering, OA1 link, OA2 reports, test_oa2r1_cold_gate, test_oa0_docs, static gates)
       Meter: pytest in /root/oa2wt on a lab DB copy, never test_database, ≤ 4 workers
       Must: 0, apart from the known fork-rewrite failures (test_format_gate ruff, test_round3 D4) and FORK_GUIDE §8 flakes rerun alone
       Plan: 0
```
