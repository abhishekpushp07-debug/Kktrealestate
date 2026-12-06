# Fork pack: everything unmerged, saved INSIDE /app (2026-12-06 11:35 UTC)

Why this exists: a platform fork re-creates /app/.git with ONE commit ("post fork init"). On 2026-12-05 it dropped every branch, tag and old commit. Only the /app working tree survived for sure. /root also survived that time, but nobody promises it will. This folder lives in the /app working tree, so it survives the fork. The files are gzip, so the fork's host-name rewrite cannot touch them.

## Contents
| File | What |
|---|---|
| `stack_r7_to_oa2.patch.gz` | `git format-patch --stdout phase-release-7..oa2`: 11 commits. 0001 = bk2, 0002 = oa1, 0003 = oa2, 0004…0011 = oa2-r1 (see `stack_commits.txt`). **Proved:** applied on phase-release-7 it rebuilds oa2's tree exactly (tree f706607ad8a4…, equal to `oa2^{tree}`). |
| `stack_commits.txt` | the 11 commits in order (old hashes from the a6bdb26-based repo) |
| `stack_files.txt` | the 135 files the stack changes vs phase-release-7 (none overlaps /app's uncommitted docs) |
| `oa2wt_uncommitted.diff.gz` | the one uncommitted edit in /root/oa2wt: `backend/tools/lab/oa2r1_lab.py` (overload lab counts dropped calls as failures; lab-only) |
| `oa2_r1_evidence.tar.gz` | /root/oa2wt/memory/qa/phaseOA2/r1/ (untracked OA2-r1 gate evidence: lab, tie-out, golden, fin, proof, boot, speed) |
| `root_lab_scripts.tar.gz` | /root/oa2r1 scripts, /root/gr scripts, /root/HANDOFF_oa2r1.md, HANDOFF_oa2.md, bk_srv/bk2_srv/bk_rs/bk2_rs/merge_check/bkpytest .sh |
| `tags.txt`, `all_commits.txt`, `oa2wt_status.txt` | the git state at save time |
| `SHA256SUMS` | run `sha256sum -c SHA256SUMS` first |

Full-history copy (if /root survives): `/root/gr/kkt_branches.bundle` (147 MB, refreshed 2026-12-06 11:35; holds main a6bdb26, bk2, oa1, oa2 = f025368 and 4 tags; `git bundle verify` okay). Its history is rooted at a6bdb26, which won't exist after another fork. Use it to regenerate patches or to compare, not to merge.

## Restore after a fork (only if `git tag` no longer shows phase-bk2 / phase-oa1 / phase-oa2)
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
git -C /root/oa2wt am --3way /root/fp/m/0004 /root/fp/m/0005 /root/fp/m/0006 /root/fp/m/0007 /root/fp/m/0008 /root/fp/m/0009 /root/fp/m/0010 /root/fp/m/0011
zcat /app/memory/forkpack/oa2wt_uncommitted.diff.gz | git -C /root/oa2wt apply
tar -xzf /app/memory/forkpack/oa2_r1_evidence.tar.gz -C /root/oa2wt
# 5. verify: the changed-file list must equal stack_files.txt
diff <(git -C /app diff --name-only $NEW oa2 | sort) <(sort /app/memory/forkpack/stack_files.txt) && echo STACK OK
# 6. per worktree: cp /app/backend/.env backend/.env; cp /app/frontend/.env frontend/.env; ln -s /app/frontend/node_modules frontend/node_modules
# 7. refresh: git -C /app bundle create /root/gr/kkt_branches.bundle --all
```
If `git am --3way` stops on a file the fork rewrote (preview host name), take the branch side for code, keep main's side for the rewritten host line, then `git am --continue`. Write down every such file.
