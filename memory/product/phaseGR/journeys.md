# Phase GR journeys (restore the branches)

- id: JRN-665
  steps: list branches and tags in /app's git after the restore
  expected: branches main, bk2, oa1, oa2 exist; tags phase-release-7 (= a6bdb26), phase-bk2, phase-oa1, phase-oa2 exist; each tag message names its old hash (e82003a, c17c937, f95a751, aaa9f24)

- id: JRN-666
  steps: run the manifest compare between each restored branch and its old folder (/root/old_wt/bk2wt, oa1wt, oa2wt)
  expected: 0 differing files on all three; the report lists every file kept at main's version under memory/, e1_tests/, test_reports/ and why

- id: JRN-667
  steps: open the stack history: `git log --oneline main..oa2`
  expected: exactly 3 commits in order bk2 → oa1 → oa2; `git diff phase-oa1 phase-oa2 --stat` touches owner-app files only (routers/owner_app.py, services/owner_app*, tools/owner_app_docs, docs/owner-app, tests, memory/qa/phaseOA2 …), no booking/receipt code

- id: JRN-668
  steps: check main and the live preview after the restore
  expected: `git diff a6bdb26 main -- backend frontend docs ':!backend/e1_tests'` is empty; /api/health says ok; the website opens and logs in as before

- id: JRN-669
  steps: run each pocket's own tests on its restored branch on a lab DB copy
  expected: BK2 numbering tests, OA1 link/approve/unlink tests, OA2 report tests, test_oa0_docs and the static gates all pass (known flakes rerun alone and pass)

- id: JRN-670
  steps: try to change a file in /root/old_wt/oa2wt; list /root/gr/
  expected: the old folders are read-only; kkt_branches.bundle exists and `git bundle verify` says ok with 4 tags
