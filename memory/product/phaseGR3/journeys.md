# Phase GR3 journeys (restore the stack after fork #4)

- id: JRN-714
  steps: list branches and tags in /app's git after the restore
  expected: branches main, bk2, oa1 and oa2 exist. Tags phase-release-7 (= cd3112c), phase-bk2, phase-oa1, phase-oa2 and phase-oa2-r1 exist. Each tag message names its older hashes (release-7: e82003a / a6bdb26 / 95ea52b; bk2: c17c937 / f77f19e / 4e207ce; oa1: f95a751 / c38064f / 58f68c0; oa2: aaa9f24 / e083069 / f624c50; oa2-r1: f025368 / 4c88561, tag 7c1e1a2).

- id: JRN-715
  steps: open the stack history with `git log --oneline main..oa2`
  expected: exactly 13 commits, in the order of the old forkpack/stack_commits.txt (bk2, oa1, oa2, then the 10 oa2-r1 commits), with the same subjects. phase-oa2-r1 points at the top commit.

- id: JRN-716
  steps: in the scratch clone of the old bundle, diff old 95ea52b against cd3112c and read the class list
  expected: every changed path is in class a (TF test files + 2 helpers), b (memory/ docs) or c (historical test reports). Class d is empty, so the backend app code, frontend/src, frontend/public, docs/ and every requirements/config file equal Release 7 byte for byte.

- id: JRN-717
  steps: for each of phase-bk2, phase-oa1, phase-oa2 and phase-oa2-r1, compare the new commit's tree with the old bundle commit of the same name
  expected: 0 files that the stack changed and main did not differ by SHA-256. Every differing path is one that main changed after 95ea52b, and each is explained in gr3_report.md. Any `am --3way` conflict is listed with its resolution. A test file changed by both TF and the stack keeps both changes.

- id: JRN-718
  steps: check main and the live preview after the restore
  expected: `git diff cd3112c main -- ':!memory'` is empty. `git status --porcelain` shows no tracked change outside memory/. /api/health says ok, /api/openapi.json is 200, and the website logs in as before.

- id: JRN-719
  steps: run the stack's own tests in the new /root/oa2wt on a lab DB copy
  expected: BK2 numbering, OA1 link/approve/unlink, OA2 report tests, test_oa2r1_cold_gate (15) and test_oa0_docs pass. Static gates pass, including test_format_gate (ruff) and test_round3 D4, because oa2 now carries TF. Known flakes are rerun alone and pass.

- id: JRN-720
  steps: check the durable copies
  expected: `git bundle verify /root/gr/kkt_branches.bundle` says ok and lists main, bk2, oa1, oa2 and the 5 tags. forkpack `sha256sum -c` is OK on the regenerated files. The regenerated series, applied in a throwaway worktree on cd3112c, rebuilds `oa2^{tree}` exactly. /root/old_wt3/oa2wt is read-only and passes its seal. At least 1.5 GB is free on disk. gr3_report.md lists hashes, tags, conflicts, disk before/after and the lab DBs present.
