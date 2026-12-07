# Phase MG journeys (merges into main)

- id: JRN-740
  steps: merge bk2 into main, then run the after-merge gate
  expected: no conflict outside memory/; health shows the new build; SERVED == FRESH; the preview DB shows only the expected bk2 boot writes; bk2 own tests + static gates pass; isolation 0 leaks; tag phase-bk2-merged

- id: JRN-741
  steps: merge oa1 into main, then run the after-merge gate
  expected: same as JRN-740. The preview DB gains only the ownerapp.phone.link permission row, the Super Admin role update and the owner_app_links collection + indexes; tag phase-oa1-merged

- id: JRN-742
  steps: merge oa2 (phase-oa2-r2) into main, then run the after-merge gate
  expected: same as JRN-740, with the OA2 own tests (incl. cold gate 15) and the static gates (the B023 fix included) green; tag phase-oa2-merged

- id: JRN-743
  steps: merge ka into main, install uvicorn 0.27.1 in the preview environment, restart, then run the after-merge gate
  expected: `pip show uvicorn` = 0.27.1 with no other package change and pip check clean; test_ka_keepalive passes on the preview's own install; health ok; tag phase-ka-merged

- id: JRN-744
  steps: merge cm into main, then run the after-merge gate
  expected: same as JRN-740, with test_cm_read_model_owner 7/7; tag phase-cm-merged

- id: JRN-745
  steps: after the 5th merge, compare main with the proven trial-merge tree, then run the full suites and the matrix alone ×3
  expected: 0 paths outside memory/ differ; the full suites 4×1 sa + rs give 0 failures (§8 load flakes rerun alone); the matrix is green 3 of 3

- id: JRN-746
  steps: read memory/qa/phaseMG/mg_report.md and check the durable copies
  expected: one row per merge (hash, conflicts and resolutions, DB diff, tests, build); the bundle verifies, with every merged tag; the forkpack can rebuild main's tree from phase-release-7 exactly
