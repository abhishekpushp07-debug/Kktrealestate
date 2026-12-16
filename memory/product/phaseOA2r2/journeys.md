# Phase OA2-r2 journeys (stack gate fixes)

- id: JRN-735
  steps: run test_static_gates::test_ruff_undefined_unused_bugbear_whole_backend on the new oa2 tip and on the rebased ka
  expected: passes, with no new noqa or rule exclusion. The diff of oa2r1_lab.py is the explicit loop-variable binding only

- id: JRN-736
  steps: read the (b) diagnosis in oa2r2_report.md
  expected: it names the earlier test(s) and the exact leftover state, and says whether it is test pollution (b-T) or app behaviour (b-A), with a bisect log showing the minimal failing order

- id: JRN-737
  steps: run the minimal failing order from JRN-736 before and after the fix, then shard 1 in its exact order 3 times
  expected: it fails before the fix and passes after it. Shard 1 is green 3 of 3. If the cause was b-A, the new regression test fails on the old code and passes on the new code

- id: JRN-738
  steps: run the full backend suites on the rebased ka, 4 shards × 1 worker, sa and rs
  expected: 0 failures (only the §8 load flakes, rerun alone and passing)

- id: JRN-739
  steps: check the rebase and the durable copies
  expected: the rebased ka = the new oa2 tree + exactly the old KA diff (0 other paths). Tags phase-oa2-r2 and phase-ka-r1 exist (the old tags are kept). The trial merge of cm onto the rebased ka is clean, with CM + KA + stack-own tests green. The forkpack series re-apply exactly, and the bundle verifies
