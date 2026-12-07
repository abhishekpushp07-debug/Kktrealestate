# Fork pack: everything unmerged, saved INSIDE /app (regenerated 2026-12-06 ~18:55 UTC by GR3 on the fork-#4 base cd3112c; first made 11:35 UTC)

Why this exists: a platform fork re-creates /app/.git with ONE commit ("post fork init"). On 2026-12-05 it dropped every branch, tag and old commit. Only the /app working tree survived for sure. /root also survived that time, but nobody promises it will. This folder lives in the /app working tree, so it survives the fork. The files are gzip, so the fork's host-name rewrite cannot touch them.

## Contents
| File | What |
|---|---|
| `stack_r7_to_ka.patch.gz` | `git format-patch --stdout phase-release-7..ka`: 18 commits. 0001 = bk2, 0002 = oa1, 0003 = oa2 (tag phase-oa2), 0004…0013 = oa2-r1 (0013 = tag phase-oa2-r1), 0014 = oa2-r2 (a) B023, 0015 = oa2-r2 (b) mc1 fixture (tag phase-oa2-r2), 0016 = ka uvicorn 0.27.1 + test_ka_keepalive.py, 0017 = ka report (tag phase-ka-r1), 0018 = oa2-r2 report; see `stack_commits.txt`. **Proved 2026-12-07 14:24 UTC (OA2-r2):** `git am --3way` on phase-release-7 (cd3112c) in a throwaway worktree rebuilds `ka^{tree}` 2a6d70e exactly. |
| `stack_commits.txt` | the 18 commits in order (0001…0013 from GR3; 0014/0015 = oa2 eea2a33/8a83525; 0016/0017 = ka rebased c266261/bb2d44d; 0018 = 5e3ad9f) |
| `stack_files.txt` | the 341 files the stack changes vs phase-release-7 |
| `oa2_r1_evidence.tar.gz` | a copy of memory/qa/phaseOA2/r1/ (now COMMITTED on oa2 in 0013; kept as a second copy: gate, speed, finish/ dropped-call check, gate races, keep-alive repro) |
| `root_lab_scripts.tar.gz` | /root/oa2r1, /root/gr, /root/gr2 and /root/oa2r1f scripts, /root/HANDOFF_oa2r1.md, HANDOFF_oa2.md, HANDOFF_gr2.md, bk_srv/bk2_srv/bk_rs/bk2_rs/merge_check/bkpytest .sh |
| `oa2r2_lab_scripts.tar.gz` | /root/oa2r2 scripts (runf.sh, bis.sh, chain.sh, the lab-only probe, steps.md) + /root/HANDOFF_oa2r2.md |
| `ka_lab_scripts.tar.gz` | /root/ka scripts (lab.sh, arm.py, runf.sh, shards.sh, chain1…5.sh, j693.sh, ov_summary.py, steps.md) + /root/HANDOFF_ka.md |
| `tags.txt`, `all_commits.txt`, `oa2wt_status.txt` | the git state at save time (/root/oa2wt is clean: `oa2wt_uncommitted.diff.gz` was REMOVED 2026-12-06 14:08, its edit is commit 0012) |
| `SHA256SUMS` | run `sha256sum -c SHA256SUMS` first |

Full-history copy (if /root survives): `/root/gr/kkt_branches.bundle` (155 MB, written by GR3 2026-12-06; holds main cd3112c, bk2, oa1, oa2 = 99c8f00 and 5 tags incl. phase-oa2-r1; `git bundle verify` okay). Its history is rooted at cd3112c, which won't exist after another fork. The fork-#3 bundle (rooted at 95ea52b) is kept as `/root/gr/kkt_branches_fork3.bundle`. Use it to regenerate patches or to compare, not to merge.

## Restore after a fork (only if `git tag` no longer shows phase-bk2 / phase-oa1 / phase-oa2 / phase-oa2-r1)
```bash
cd /app/memory/forkpack && sha256sum -c SHA256SUMS
cd /app && NEW=$(git rev-parse HEAD)
# 1. main must equal R7 app code (expect only the fork's host-name rewrite in tests/docs):
git diff --stat $NEW -- backend frontend docs ':!backend/e1_tests' | tail -3   # nothing outside tests/fixtures
git tag -a phase-release-7 -m "Release 7 (orig e82003a; a6bdb26 after fork 1; 95ea52b after fork 3; cd3112c after fork 4); re-tagged after fork on $(date -u +%F)" $NEW
# 2. move dead worktree folders aside (their .git points at a missing dir)
mkdir -p /root/old_wt2 && for w in bk2wt oa1wt oa2wt; do [ -e /root/$w ] && mv /root/$w /root/old_wt2/; done; git worktree prune
# 3. split the series
rm -rf /root/fp && mkdir -p /root/fp/m && zcat /app/memory/forkpack/stack_r7_to_ka.patch.gz > /root/fp/s.mbox && git mailsplit -o/root/fp/m /root/fp/s.mbox
# 4. rebuild the stack (disk tight: use `--no-checkout` + sparse checkout skipping memory/qa/phase3r/ like phase GR did)
git worktree add -b bk2 /root/bk2wt $NEW && git -C /root/bk2wt am --3way /root/fp/m/0001 && git tag -a phase-bk2 -m "BK2 (orig c17c937, f77f19e after fork 1, 4e207ce after fork 3, 77d429b after fork 4)" bk2
git worktree add -b oa1 /root/oa1wt bk2 && git -C /root/oa1wt am --3way /root/fp/m/0002 && git tag -a phase-oa1 -m "OA1 (orig f95a751, c38064f after fork 1, 58f68c0 after fork 3, 076e6f7 after fork 4)" oa1
git worktree add -b oa2 /root/oa2wt oa1 && git -C /root/oa2wt am --3way /root/fp/m/0003 && git tag -a phase-oa2 -m "OA2 (orig aaa9f24, e083069 after fork 1, f624c50 after fork 3, be43177 after fork 4)" oa2
git -C /root/oa2wt am --3way /root/fp/m/00{04,05,06,07,08,09,10,11,12,13} && git tag -a phase-oa2-r1 -m "OA2-r1 (old tip f025368; 4c88561 tag 7c1e1a2 after fork 3; 99c8f00 tag 3b97a34 after fork 4)" oa2
git -C /root/oa2wt am --3way /root/fp/m/00{14,15} && git tag -a phase-oa2-r2 -m "OA2-r2 (orig 8a9eaf4 -> 8a83525)" oa2
git worktree add -b ka /root/kawt oa2 && git -C /root/kawt am --3way /root/fp/m/00{16,17} && git tag -a phase-ka-r1 -m "KA-r1 (orig 7de3d6c -> bb2d44d on phase-oa2-r2)" ka && git -C /root/kawt am --3way /root/fp/m/0018
# (the old phase-ka 664e8eb -> 936a06c on phase-oa2-r1 lives in the bundle; it is not rebuilt from this series)
# (no uncommitted diff and no separate evidence tar to apply any more: both are in 0012 / 0013)
# 5. verify: the changed-file list must equal stack_files.txt
diff <(git -C /app diff --name-only $NEW ka | sort) <(sort /app/memory/forkpack/stack_files.txt) && echo STACK OK
# 6. per worktree: cp /app/backend/.env backend/.env; cp /app/frontend/.env frontend/.env; ln -s /app/frontend/node_modules frontend/node_modules
# 7. refresh: git -C /app bundle create /root/gr/kkt_branches.bundle --all
```
If `git am --3way` stops on a file the fork rewrote (preview host name), take the branch side for code, keep main's side for the rewritten host line, then `git am --continue`. Write down every such file.

- 2026-12-06 13:30 UTC: **fork #3 restore OK** (phase GR2): main 95ea52b, all 11 patches applied clean (no 3-way fallback, no conflict), STACK OK, 0 of 190 manifest paths differ from /root/old_wt2/oa2wt; one worktree /root/oa2wt (sparse); bundle /root/gr/kkt_branches.bundle refreshed. Report: memory/qa/phaseGR2/gr2_report.md.
- 2026-12-06 14:10 UTC: **refreshed after OA2-r1** (phase-oa2-r1 = tag 7c1e1a2 → 4c88561): 13 commits, 220 files; series re-proved on phase-release-7 (tree 8f7060dfac5e… = oa2^{tree}); `oa2wt_uncommitted.diff.gz` removed (committed as 0012); SHA256SUMS regenerated.
- 2026-12-06 18:55 UTC: **fork #4 restore: OK** (phase GR3): main cd3112c = phase-release-7 (tag 296d616); all 13 patches applied clean with `git am --3way` (0 stops); bk2 77d429b, oa1 076e6f7, oa2 be43177, phase-oa2-r1 = 99c8f00 (oa2 tip); STACK OK (220 files); per-tag tree proof vs the fork-#3 bundle: only the 135 paths main changed since 95ea52b differ (all = cd3112c), 0 SHA-256 mismatches on stack paths; class-d (app code) paths 95ea52b→cd3112c: 0; forkpack regenerated on cd3112c and re-proved (tree f4c98271c1ac = oa2^{tree}). Report: memory/qa/phaseGR3/gr3_report.md.
- 2026-12-06 20:35 UTC: **phase-tf** tagged (tag cfbbb7b) on cd3112c = the same commit as phase-release-7 (TF wrap-up; report memory/qa/phaseTF/tf_report.md). tags.txt + SHA256SUMS refreshed; the patch series phase-release-7..oa2 is unchanged (not regenerated). After a fork re-create it with: `git tag -a phase-tf -m "TF (orig cfbbb7b on cd3112c)" $NEW` (same commit as phase-release-7).
- 2026-12-07 08:33 UTC: **CM series added** (phase CM fix): `cm_from_main.patch.gz` = `git format-patch main..cm` (2 commits: dd22b23 fix, 555746e report; base main b5692e6), `cm_commits.txt`, `cm_files.txt` (49 paths, 2 outside memory/). Proved: `git am --3way` on b5692e6 in a throwaway worktree rebuilds `cm^{tree}` c194725afa99 exactly. Tag **phase-cm** = b94b0c7 → 555746e. Restore after a fork: on the new post-fork commit NEW, `git checkout -b cm NEW && zcat memory/forkpack/cm_from_main.patch.gz | git am --3way && git tag -a phase-cm -m "CM (orig b94b0c7 → 555746e on b5692e6)"`. Merge order: bk2 → oa1 → oa2 → ka → cm (last).
- 2026-12-07 12:25 UTC: **phase-ka** = tag 664e8eb → 936a06c (branch ka on phase-oa2-r1 99c8f00: 0c12f10 uvicorn 0.25.0 → 0.27.1 + regression test, 936a06c report). Stack series regenerated as `stack_r7_to_ka.patch.gz` (15 commits, 296 files), re-proved = `ka^{tree}` e897714adb77; cm series unchanged and re-proved on b5692e6 = `cm^{tree}` c194725afa99. The ka venv is NOT in the pack: the lab re-creates it (`cp -a /root/.venv /var/lib/kkt_lab/ka_venv && .../bin/python -m pip install --no-deps uvicorn==0.27.1`). Merge order: bk2 → oa1 → oa2 → ka → cm. Report: memory/qa/phaseKA/ka_report.md (on ka).
- 2026-12-07 14:25 UTC: **OA2-r2**: phase-oa2-r2 = 8a9eaf4 → 8a83525 (oa2 + eea2a33 B023 + 8a83525 mc1 fixture); ka rebased (c266261, bb2d44d) = phase-ka-r1 7de3d6c → bb2d44d, Q-287 exact; + 5e3ad9f oa2-r2 report. Stack series regenerated (18 commits, 341 files) re-proved = `ka^{tree}` 2a6d70e; cm series unchanged, re-proved on b5692e6 = c194725. Old tags phase-oa2-r1/phase-ka kept. Merge order: bk2 → oa1 → oa2 → ka → cm.
- 2026-12-07 14:38 UTC MG: **phase-bk2-merged** = merge commit d5e94a7 (pre-merge-bk2 = 5d8befd). Gate: health build d5e94a7, SERVED == FRESH, openapi 200, DB diff = speed_samples +2 only (plain boots), own+static 40/40 sa+rs, isolation 0 leaks.
- 2026-12-07 14:47 UTC MG: **phase-oa1-merged** = merge commit 199bb36 (pre-merge-oa1 = 55d66ca). Gate: build 199bb36, SERVED == FRESH (frontend restarted), openapi 200, DB diff = the OA1 expected writes (ownerapp.phone.link permission, KKT Super Admin gains it, owner_app_links 0 docs + 5 indexes) + plain-restart telemetry, own+static 86/86 sa+rs, isolation 0 leaks.
- 2026-12-07 16:51 UTC MG: attempt 1 of oa2/ka/cm (091ca99/88a36c0/5bd07fa, tags *-attempt1) was reset: the final suite found 7 unregistered owner-app error codes + 4 statuses (hidden on branches: test_error_registry scanned /app/backend); fixed on oa2 = phase-oa2-r3 027b446 -> 63371c2; ka rebased = phase-ka-r2. **phase-oa2-merged** = merge commit c95f3cb (pre-merge-oa2 = ea573dc). Gate: build c95f3cb, SERVED == FRESH, openapi 200, DB diff = speed_samples +1 only, own+static+registry 125/125 sa+rs, isolation 0 leaks.
- 2026-12-07 16:58 UTC MG: **phase-ka-merged** = merge commit 658dc99 (pre-merge-ka = 921e863; ka = f365266 on phase-oa2-r3). Preview env: uvicorn 0.25.0 -> 0.27.1 only, pip check clean, env == requirements.txt. Gate: build 658dc99, SERVED == FRESH, openapi 200, DB diff = speed_samples +1 only, own+static+registry+keepalive 86/86 sa+rs, isolation 0 leaks.
- 2026-12-07 17:07 UTC MG: **phase-cm-merged** = merge commit 4b59ef7 (pre-merge-cm = b7bf33f; cm = 555746e). Gate: build 4b59ef7, SERVED == FRESH, openapi 200, DB diff = speed_samples +1 only, own+static+registry 94/94 sa+rs, isolation 0 leaks. main outside memory/ == git merge-tree ka cm (0 paths).
