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
