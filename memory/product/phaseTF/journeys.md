# Phase TF journeys (fork-proof tests)

- id: JRN-686
  steps: on main after TF, run test_format_gate and test_round3
  expected: both are green, including test_backend_ruff_format_clean, test_d4_copied_preview_url_on_the_prod_site_stays_dormant_red and test_d4_matching_host_switches_on_preview_and_prod

- id: JRN-687
  steps: in a throwaway copy, replace `owner-pulse--9wex5o8j` in every tracked file with a LONGER fake slug, then run test_format_gate and test_round3
  expected: 0 failures

- id: JRN-688
  steps: repeat JRN-687 with a SHORTER fake slug
  expected: 0 failures

- id: JRN-689
  steps: search the tracked test files (backend/tests, backend/e1_tests, tests/) for any real preview slug (flat-ledger-11, hindu-oa2-preview, owner-pulse) as a literal
  expected: 0 hits. The shared test helper is the only place a sample preview-style host is built, and it contains no real slug.

- id: JRN-690
  steps: compare the collected test ids before and after TF, and read the diff of each edited test
  expected: the same node ids, no test removed, no expected outcome weakened

- id: JRN-691
  steps: run `git diff --stat 95ea52b phase-tf`
  expected: only files under backend/tests, backend/e1_tests and tests/ change. backend app code, frontend/src and docs/ are untouched. /api/health is ok after a restart and the website logs in as before.

- id: JRN-692
  steps: run the full backend suites on main after TF, 4 shards × 1 worker, sa and rs, on a lab DB copy
  expected: 0 failures (known flakes from FORK_GUIDE §8 are rerun alone and pass)

## Added after fork #4 (TF wrap-up)

- id: JRN-721
  steps: after fork #4, search backend/tests, backend/e1_tests and tests/ for `owner-app-restore`, `8bh5oyu4`, `owner-pulse`, `9wex5o8j`, `hindu-oa2-preview`, `flat-ledger-11`, `14w2803g` and `18pq6xp9`; then search memory/product/FORK_GUIDE.md for `owner-app-restore--8bh5oyu4.preview` (proof the rewrite really ran)
  expected: 0 hits in the 3 test folders. At least 1 hit in the docs, which shows the fork's rewrite ran and skipped the tests. The TF files in cd3112c equal the TF output (any difference listed in tf_report.md).

- id: JRN-722
  steps: on main, run test_connection_matrix_all_green alone in rs mode on a lab DB copy, then run test_format_gate and test_round3
  expected: all pass, including test_backend_ruff_format_clean and the two D4 tests. If the matrix test fails alone, the wrap-up stops and reports it.

- id: JRN-723
  steps: list tags and read memory/qa/phaseTF/tf_report.md
  expected: phase-tf exists, on cd3112c or on one follow-up commit that changes test files only. The report has one row per JRN-686…692 and JRN-721…722 and per Q-261…264 and Q-280, with numbers.
