# Phase GR3: Restore the unmerged stack after fork #4

- Version: phase-gr3 (git + tooling only; no app change on main)

## Goal
Fork #4 (2026-12-06 ~18:29 UTC) re-created /app's git again. Main is now ONE commit, `cd3112c "post fork init"`, with no branches and no tags. The preview stays https://owner-app-restore--8bh5oyu4.preview.emergentagent.com, and env_slug is now `owner-app-restore--8bh5oyu4` (before: `owner-pulse--9wex5o8j`).

What `cd3112c` holds (the fork committed the whole working tree):
- the Release 7 app code (same as 95ea52b, which no longer exists in /app's git);
- the TF work that was uncommitted at fork time: `backend/tests/sample_hosts.py`, `tests/preview_url.py` and the 27 reworked test files (log: /root/tf/steps.md);
- the docs commits made after 95ea52b (ce9a958 docs, 274ee97 "Auto-generated changes"), plus the later doc edits (FORK_GUIDE "IF FORK #4", overview);
- the fork-#4 host rewrite. It rewrote the FULL host `owner-pulse--9wex5o8j.preview.emergentagent.com` into `owner-app-restore--8bh5oyu4.preview.emergentagent.com` in docs (for example FORK_GUIDE line 22). The orchestrator found 0 hits of any preview slug in backend/tests, backend/e1_tests and tests/.

The work is NOT lost:
- `/app/memory/forkpack/` passes `sha256sum -c` (checked 18:31 UTC). It holds the 13-commit series phase-release-7..oa2 (0001 bk2, 0002 oa1, 0003 oa2, 0004…0013 oa2-r1; 0013 = phase-oa2-r1).
- /root survived: `/root/gr/kkt_branches.bundle` (14:04 UTC; main 95ea52b, bk2, oa1, oa2 = 4c88561, 5 tags), `/root/oa2wt` (fork-#3 folder, dead `.git` pointer, clean at 14:05), `/root/old_wt2/` (fork-#2 archive, sealed), /root/tf (TF logs).
- Lab DBs survived in Mongo: kkt_r5_src, kkt_volume, kkt_oa2_src, kkt_cx_src, kkt_oa2_diag, kkt_test_migtest.

This pocket puts bk2, oa1, oa2 and the r1 commits back into /app's git as branches and tags, on top of cd3112c, and proves every file is right. Main does not change.

## Decisions (orchestrator)
- **Base and first tag:** tag `cd3112c` as `phase-release-7`. The tag message names e82003a (original), a6bdb26 (fork #1), 95ea52b (fork #3), and says that this commit also carries the TF test files and docs, while the app code equals Release 7.
- **Proof that main's app code = Release 7:** make a scratch bare clone of the bundle OUTSIDE /app (for example `/root/gr3/old.git`). Never fetch the bundle into /app's git: its history is dead and would only bloat /app/.git. Diff old `95ea52b^{tree}` against `cd3112c^{tree}` and sort every changed path into one of these classes:
  - (a) TF test files and the 2 helpers;
  - (b) memory/ docs;
  - (c) historical test reports (`test_reports/`, `e1_test_reports/`);
  - (d) anything else.
  Class (d) must be EMPTY for `backend/` outside its test folders, `frontend/src`, `frontend/public`, `docs/` and every config or requirements file.
- **Method:** the commands in `/app/memory/forkpack/README.md`, with NEW = cd3112c. Apply 0001 → bk2, 0002 → oa1, 0003 → oa2, then 0004…0013 on oa2.
  - Tags: phase-bk2, phase-oa1, phase-oa2 (on the 0003 commit) and phase-oa2-r1 (on the 0013 commit). Each message names all of its older hashes.
- **Conflict rule:** `git am --3way` may stop because cd3112c changed a file after the patches were made. The 3-way base blob may also be missing in the new repo.
  - Code files: take the branch (patch) side.
  - Files under memory/ (docs, forkpack, reports): keep main's side, unless the file is the pocket's own report or evidence that exists only on the branch.
  - A test file changed by both TF and the stack: apply both changes, so TF's host handling AND the stack's new cases are both kept.
  - Write every such file and its resolution in the report.
- **Tree proof per tag (stronger than STACK OK):** for each of bk2, oa1, oa2 and oa2-r1, compare the NEW commit's tree with the OLD commit of the same name in the scratch clone.
  - Every differing path must be one that main changed between old 95ea52b and cd3112c (classes a, b, c).
  - Its content must equal cd3112c's, or the recorded merge of both.
  - Every path the stack changes and main did not must be byte-identical (SHA-256) to the old commit.
  - The old `forkpack/stack_files.txt` check is also run, and each listed difference is explained.
- **Worktrees:**
  - Move the dead `/root/oa2wt` to `/root/old_wt3/oa2wt`. First prove it is clean and equal to the bundle's oa2 tree. Make it read-only and seal it (`/root/gr/old_wt3_seal.sha256`). Never run git inside it.
  - Make ONE new worktree, `/root/oa2wt`, on oa2. Use a sparse checkout that skips `memory/qa/phase3r/`, and add the .env copies and the node_modules symlink (HANDOFF_builder_lab §0). bk2/oa1 worktrees are made only if a gate needs them.
- **Disk:** keep ≥ 1.5 GB free (2.7 GB free at start). If the disk forces it, delete `/root/old_wt2` (the fork-#2 archive), and only after the GR3 checks pass. It is superseded by the bundle and old_wt3.
- **Durable copies:**
  - Rename the 14:04 bundle to `/root/gr/kkt_branches_fork3.bundle`.
  - Write a new `/root/gr/kkt_branches.bundle --all` (main cd3112c, 4 branches, 5 tags).
  - Regenerate forkpack from the NEW base: `git format-patch --stdout phase-release-7..oa2 | gzip -9 > stack_r7_to_oa2.patch.gz`, plus stack_commits.txt, stack_files.txt, all_commits.txt, tags.txt and SHA256SUMS. Then prove that the new series, applied in a throwaway worktree on cd3112c, rebuilds `oa2^{tree}` exactly.
  - Add a dated "fork #4 restore: OK" line to forkpack/README.md.
- **Docs:** the builder updates FORK_GUIDE §2 (git table + preview + env_slug) and HANDOFF_builder_lab §0 with the new hashes, and writes `memory/qa/phaseGR3/gr3_report.md`. The orchestrator owns the top sections of FORK_GUIDE.
- **Commits on main:** only docs (memory/) after the restore, in their own commit. No tracked file outside memory/ changes on main.

## Functional requirements
- REQ-1235 [always] The system shall keep every tracked file outside memory/ on main byte-identical to cd3112c during this pocket.
- REQ-1236 [always] The system shall keep the backend app code, frontend/src, frontend/public, docs/ and every requirements/config file on cd3112c byte-identical to old 95ea52b from the bundle.
- REQ-1237 [event] When the restore runs, the system shall create branches bk2, oa1 and oa2 stacked on cd3112c in that order.
- REQ-1238 [event] When the restore runs, the system shall put the 13 forkpack commits on the branches with the same subjects in the same order.
- REQ-1239 [event] When the restore runs, the system shall make every file that the stack changes and main did not byte-identical to the same file in the old bundle commit of the same tag.
- REQ-1240 [unwanted] If `git am --3way` stops on a conflict, then the restore shall record the file and the resolution in gr3_report.md.
- REQ-1241 [unwanted] If a test file was changed by both TF and the stack, then the restore shall keep both changes in that file.
- REQ-1242 [event] When the branches exist, the system shall create the tags phase-release-7, phase-bk2, phase-oa1, phase-oa2 and phase-oa2-r1, each message naming its older hashes.
- REQ-1243 [event] When the tags are made, the system shall write /root/gr/kkt_branches.bundle holding main, bk2, oa1, oa2 and the 5 tags.
- REQ-1244 [event] When the tags are made, the system shall regenerate /app/memory/forkpack/ from the new base with fresh SHA256SUMS.
- REQ-1245 [unwanted] If the regenerated forkpack series does not rebuild oa2's tree exactly on cd3112c, then the restore shall report the pocket as failed.
- REQ-1246 [always] The restore report shall list every path that differs between old 95ea52b and cd3112c, sorted into classes a, b, c and d.

## Quality requirements
```
Q-277  Tag: Integrity.Restore
       Scale: stack-changed files (not touched by main since 95ea52b) whose SHA-256 differs between each new tag and the old bundle commit of the same tag
       Meter: manifest script over the 4 tags, scratch bare clone of the bundle
       Must: 0
       Plan: 0
Q-278  Tag: Main.AppUntouched
       Scale: class-(d) paths between old 95ea52b and cd3112c; tracked files outside memory/ changed on main during GR3; /api/health
       Meter: git diff in the scratch clone; git diff cd3112c main -- ':!memory'; curl localhost:8001/api/health
       Must: 0 / 0 / health ok
       Plan: 0 / 0 / ok
Q-279  Tag: Restore.Works
       Scale: failures in the stack's own tests on branch oa2 (BK2 numbering, OA1 link, OA2 reports, test_oa2r1_cold_gate, test_oa0_docs, static gates incl. test_format_gate and test_round3)
       Meter: pytest in /root/oa2wt on a lab DB copy (never test_database), ≤ 4 workers
       Must: 0, apart from FORK_GUIDE §8 known flakes rerun alone. test_format_gate and test_round3 now count (oa2 carries TF)
       Plan: 0
```
