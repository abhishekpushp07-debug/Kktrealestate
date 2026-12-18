# Phase GR2 journeys (restore the stack after fork #3)

- id: JRN-679
  steps: list branches and tags in /app's git after the restore
  expected: branches main, bk2, oa1, oa2 exist. Tags phase-release-7 (= 95ea52b), phase-bk2, phase-oa1 and phase-oa2 exist. Each tag message names its older hashes (e82003a/a6bdb26, c17c937/f77f19e, f95a751/c38064f, aaa9f24/e083069). There is no phase-oa2-r1 tag yet.

- id: JRN-680
  steps: open the stack history with `git log --oneline main..oa2`
  expected: exactly 11 commits, in the order of forkpack/stack_commits.txt (bk2, oa1, oa2, then the 8 oa2-r1 commits), with the same subjects.

- id: JRN-681
  steps: compare branch oa2 with forkpack/stack_files.txt and with /root/old_wt2/oa2wt
  expected: "STACK OK" (the changed-file list equals stack_files.txt). 0 of the 135 stack files differ by SHA-256 from old_wt2/oa2wt. The uncommitted lab edit (backend/tools/lab/oa2r1_lab.py) and the r1 evidence folder are present in /root/oa2wt and equal the old copies.

- id: JRN-682
  steps: check main and the live preview after the restore
  expected: `git -C /app status --porcelain` shows no tracked-file change (untracked docs are allowed). `git diff 95ea52b main` is empty. /api/health says ok with build 95ea52b. The website opens and logs in as before.

- id: JRN-683
  steps: run the stack's own tests in /root/oa2wt on a lab DB copy
  expected: BK2 numbering, OA1 link/approve/unlink, OA2 report tests, test_oa2r1_cold_gate (15) and test_oa0_docs pass. Static gates pass, except the known fork-rewrite failures (test_format_gate ruff, test_round3 D4), each named in the report. Known flakes are rerun alone and pass.

- id: JRN-684
  steps: list /root/old_wt2 and /root/gr; try to change a file in /root/old_wt2/oa2wt
  expected: the old folders are read-only and pass their seal (`sha256sum -c --quiet /root/gr/old_wt2_seal.sha256`). `git bundle verify /root/gr/kkt_branches.bundle` says ok and lists main, bk2, oa1, oa2 and the 4 tags. At least 1.5 GB is free on disk.

- id: JRN-685
  steps: read memory/qa/phaseGR2/gr2_report.md
  expected: it lists the git state (hashes, tags), any `am --3way` conflicts (expected none), disk before/after, which lab DBs exist, and every tracked file that the fork-#3 host rewrite changed versus the fork-#2 folders (the TF input list).
