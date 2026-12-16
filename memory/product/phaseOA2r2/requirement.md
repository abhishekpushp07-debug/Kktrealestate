# Phase OA2-r2: Stack gate fixes before the merges

- Version: phase-oa2-r2 (tests/lab tools only; app code unchanged)

## Goal
KA's full suites (4 shards × 1 worker, sa + rs) on the whole stack (bk2 → oa1 → oa2-r1 → ka) found 3 failures. The same 3 show on phase-oa2-r1 (control), so they are inherited from the stack and NOT caused by KA:
- **(a) Deterministic.** `test_static_gates::test_ruff_undefined_unused_bugbear_whole_backend` reports B023 at `backend/tools/lab/oa2r1_lab.py:130`.
  - A lambda `me` binds the loop variable `key`; it was added by oa2-r1 commit ed64d31.
  - The lambda is only called inside the same loop iteration, so behaviour is correct today. The linter still (rightly) flags it.
  - It would turn main's static gate red after the oa2 merge.
- **(b) Order-dependent.** `test_mc1_company_lock::test_observe_changes_nothing_and_records` and `::test_runtime_sweep_unlocks_restamps_and_relocks` fail only in shard-1 order, in both trees.
  - Alone they pass (2/2 on ka, and on oa2-r1).
  - On main without the stack, the CM full suites showed neither failure. So a test (or code) in the stack leaves state behind that these two tests see.

Golden rule: every gate must be honestly green before the merges. So (a) is fixed and (b) is diagnosed to its root cause, then fixed in the right place.

## Decisions (orchestrator)
- **Where:** fix commits go on branch `oa2`, the top of the restored stack below ka. After that, `ka` is rebased onto the new oa2 tip; its 2 commits do not touch these files.
  - Prove that the rebased ka's tree = the new oa2 tree + exactly the old KA diff (requirements.txt uvicorn line, test_ka_keepalive.py, memory/qa/phaseKA/).
  - Tags: `phase-oa2-r2` on the new oa2 tip, and `phase-ka-r1` on the rebased ka. The old tags phase-oa2-r1 and phase-ka stay, as history.
  - `cm` is not touched (it branches from main).
- **(a) fix:** bind the loop variable explicitly (for example `lambda s, key=key: …`), keeping the lab tool's behaviour identical. Do not use a `noqa` to hide it.
- **(b) diagnosis first:** find the exact earlier test (or tests) in shard-1 order whose leftover state breaks the two mc1 tests, and the exact state (DB rows, settings, a company lock flag, a module-level cache, contextvars, env, monkeypatch leaks, a running background task). Bisect the shard-1 order. Then:
  - (b-T) **Test pollution:** the polluting test, or the mc1 tests' own fixture, is made to clean up / isolate properly. Fix it in the test that owns the leak (tests only), with no check weakened or removed.
  - (b-A) **App behaviour:** for example, a stack code path leaves a company lock or stamp state that a later job sees wrongly. This is an app bug. The builder has full authority to fix it in the smallest way, in the owning code, with a regression test that fails before and passes after. It reports the design in the pocket report; the orchestrator re-checks it.
- **Gates:** the full suites 4 × 1 sa + rs on the rebased ka must be 0 failures (FORK_GUIDE §8 load flakes a3/b2 rerun alone). Also run shard 1 in its exact order 3 times, green each time. The trial merge of cm onto the rebased ka must be clean, with CM + KA + stack-own tests green.
- **Durable copies:** regenerate the forkpack stack series phase-release-7..ka (and keep the cm series), with SHA256SUMS and a README line, proving both re-apply. Refresh the bundle.
- **Report:** `memory/qa/phaseOA2r2/oa2r2_report.md` on oa2/ka.

## Functional requirements
- REQ-1267 [always] The static gate test_ruff_undefined_unused_bugbear_whole_backend shall pass on the stack without any new noqa or rule exclusion.
- REQ-1268 [always] The lab tool oa2r1_lab.py shall behave identically after the B023 fix.
- REQ-1269 [event] When the diagnosis runs, the system shall name the earlier test and the leftover state that make the two mc1 tests fail in shard-1 order.
- REQ-1270 [unwanted] If the leftover state comes from a test, then the fix shall change only test files and keep every check.
- REQ-1271 [unwanted] If the leftover state comes from app code, then the fix shall change the owning code minimally and add a regression test that fails before and passes after.
- REQ-1272 [event] When ka is rebased onto the new oa2 tip, the rebased ka's tree shall equal the new oa2 tree plus exactly the old KA diff.
- REQ-1273 [always] The fix shall keep every file of cm and every app file outside the named fix byte-identical.

## Quality requirements
```
Q-286  Tag: Gates.StackGreen
       Scale: failures in the full backend suites on the rebased ka (4 shards × 1 worker, sa + rs), plus shard 1 in its exact order ×3
       Meter: shards.sh on a lab copy, ka venv
       Must: 0 (only FORK_GUIDE §8 load flakes a3 race_status / b2 cursor count, rerun alone, pass)
       Plan: 0
Q-287  Tag: Gates.RebaseExact
       Scale: paths where the rebased ka differs from (new oa2 tree + the old KA diff)
       Meter: git diff, SHA-256 manifest
       Must: 0
       Plan: 0
```
