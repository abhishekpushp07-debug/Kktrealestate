# Fork pack: everything unmerged, saved INSIDE /app (refreshed 2026-12-06 14:10 UTC after OA2-r1; first made 11:35 UTC)

Why this exists: a platform fork re-creates /app/.git with ONE commit ("post fork init"). On 2026-12-05 it dropped every branch, tag and old commit. Only the /app working tree survived for sure. /root also survived that time, but nobody promises it will. This folder lives in the /app working tree, so it survives the fork. The files are gzip, so the fork's host-name rewrite cannot touch them.

## Contents
| File | What |
|---|---|
| `stack_r7_to_oa2.patch.gz` | `git format-patch --stdout phase-release-7..oa2`: 13 commits. 0001 = bk2, 0002 = oa1, 0003 = oa2 (tag phase-oa2), 0004…0013 = oa2-r1 (0012 = the lab edit, 0013 = r1 report + r1/ evidence; 0013 = tag phase-oa2-r1; see `stack_commits.txt`). **Proved 2026-12-06 14:08 UTC:** applied with `git am --3way` on phase-release-7 (95ea52b) in a throwaway worktree it rebuilds oa2's tree exactly (tree 8f7060dfac5e…, equal to `oa2^{tree}`). |
| `stack_commits.txt` | the 13 commits in order (hashes of the 95ea52b-based repo after fork #3) |
| `stack_files.txt` | the 220 files the stack changes vs phase-release-7 (135 code/doc files + the oa2 report and the r1/ evidence) |
| `oa2_r1_evidence.tar.gz` | a copy of memory/qa/phaseOA2/r1/ (now COMMITTED on oa2 in 0013; kept as a second copy: gate, speed, finish/ dropped-call check, gate races, keep-alive repro) |
| `root_lab_scripts.tar.gz` | /root/oa2r1, /root/gr, /root/gr2 and /root/oa2r1f scripts, /root/HANDOFF_oa2r1.md, HANDOFF_oa2.md, HANDOFF_gr2.md, bk_srv/bk2_srv/bk_rs/bk2_rs/merge_check/bkpytest .sh |
| `tags.txt`, `all_commits.txt`, `oa2wt_status.txt` | the git state at save time (/root/oa2wt is clean: `oa2wt_uncommitted.diff.gz` was REMOVED 2026-12-06 14:08, its edit is commit 0012) |
| `SHA256SUMS` | run `sha256sum -c SHA256SUMS` first |

Full-history copy (if /root survives): `/root/gr/kkt_branches.bundle` (155 MB, refreshed 2026-12-06 14:07; holds main 95ea52b, bk2, oa1, oa2 = 4c88561 and 5 tags incl. phase-oa2-r1; `git bundle verify` okay). Its history is rooted at 95ea52b, which won't exist after another fork. Use it to regenerate patches or to compare, not to merge.

## Restore after a fork (only if `git tag` no longer shows phase-bk2 / phase-oa1 / phase-oa2 / phase-oa2-r1)
```bash
cd /app/memory/forkpack && sha256sum -c SHA256SUMS
cd /app && NEW=$(git rev-parse HEAD)
# 1. main must equal R7 app code (expect only the fork's host-name rewrite in tests/docs):
git diff --stat $NEW -- backend frontend docs ':!backend/e1_tests' | tail -3   # nothing outside tests/fixtures
git tag -a phase-release-7 -m "Release 7 (orig e82003a; a6bdb26 after fork 1); re-tagged after fork on $(date -u +%F)" $NEW
# 2. move dead worktree folders aside (their .git points at a missing dir)
mkdir -p /root/old_wt2 && for w in bk2wt oa1wt oa2wt; do [ -e /root/$w ] && mv /root/$w /root/old_wt2/; done; git worktree prune
# 3. split the series
rm -rf /root/fp && mkdir -p /root/fp/m && zcat /app/memory/forkpack/stack_r7_to_oa2.patch.gz > /root/fp/s.mbox && git mailsplit -o/root/fp/m /root/fp/s.mbox
# 4. rebuild the stack (disk tight: use `--no-checkout` + sparse checkout skipping memory/qa/phase3r/ like phase GR did)
git worktree add -b bk2 /root/bk2wt $NEW && git -C /root/bk2wt am --3way /root/fp/m/0001 && git tag -a phase-bk2 -m "BK2 (orig c17c937, f77f19e after fork 1)" bk2
git worktree add -b oa1 /root/oa1wt bk2 && git -C /root/oa1wt am --3way /root/fp/m/0002 && git tag -a phase-oa1 -m "OA1 (orig f95a751, c38064f after fork 1)" oa1
git worktree add -b oa2 /root/oa2wt oa1 && git -C /root/oa2wt am --3way /root/fp/m/0003 && git tag -a phase-oa2 -m "OA2 (orig aaa9f24, e083069 after fork 1)" oa2
git -C /root/oa2wt am --3way /root/fp/m/00{04,05,06,07,08,09,10,11,12,13} && git tag -a phase-oa2-r1 -m "OA2-r1 (… name the older tag hash 7c1e1a2 / commit 4c88561)" oa2
# (no uncommitted diff and no separate evidence tar to apply any more: both are in 0012 / 0013)
# 5. verify: the changed-file list must equal stack_files.txt
diff <(git -C /app diff --name-only $NEW oa2 | sort) <(sort /app/memory/forkpack/stack_files.txt) && echo STACK OK
# 6. per worktree: cp /app/backend/.env backend/.env; cp /app/frontend/.env frontend/.env; ln -s /app/frontend/node_modules frontend/node_modules
# 7. refresh: git -C /app bundle create /root/gr/kkt_branches.bundle --all
```
If `git am --3way` stops on a file the fork rewrote (preview host name), take the branch side for code, keep main's side for the rewritten host line, then `git am --continue`. Write down every such file.

- 2026-12-06 13:30 UTC: **fork #3 restore OK** (phase GR2): main 95ea52b, all 11 patches applied clean (no 3-way fallback, no conflict), STACK OK, 0 of 190 manifest paths differ from /root/old_wt2/oa2wt; one worktree /root/oa2wt (sparse); bundle /root/gr/kkt_branches.bundle refreshed. Report: memory/qa/phaseGR2/gr2_report.md.
- 2026-12-06 14:10 UTC: **refreshed after OA2-r1** (phase-oa2-r1 = tag 7c1e1a2 → 4c88561): 13 commits, 220 files; series re-proved on phase-release-7 (tree 8f7060dfac5e… = oa2^{tree}); `oa2wt_uncommitted.diff.gz` removed (committed as 0012); SHA256SUMS regenerated.
