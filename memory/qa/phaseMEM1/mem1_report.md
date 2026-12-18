# MEM1 report: the CI build test builds with build.js's own defaults (2026-12-18 20:52–21:05 UTC)

Builder: web_app_dev (fork-#6 job). Branch `mem1` = b4cbff28 (rebuilt by GR5 from the dead /root/mem1wt; the old 8c1a18c6 was lost in fork #6), worktree /root/mem1wt. Brief: [phaseR1222/requirement.md](../../product/phaseR1222/requirement.md) pocket A. Evidence: `evidence/`.

## The change (test-only)
- `backend/tests/test_ci_build.py` (+31 −3): the test drops the inherited build settings (`INHERITED`: DISABLE_ESLINT_PLUGIN, ESLINT_NO_DEV_ERRORS, GENERATE_SOURCEMAP, INLINE_RUNTIME_CHUNK, NODE_OPTIONS, PUBLIC_URL, REACT_APP_BASE_PATH, BUILD_PATH) before `yarn build`, so build.js applies its OWN defaults, as the deploy does. It then asserts them: `_deploy_defaults()` reads them from build.js, and `_assert_deploy_defaults()` checks GENERATE_SOURCEMAP=false, INLINE_RUNTIME_CHUNK=false, PUBLIC_URL=/, NODE_OPTIONS=--max-old-space-size=2048, the `[build] PUBLIC_URL=/ REACT_APP_BASE_PATH=/` line, no .map file, and `src="/static/js/` in index.html.
- **build.js is not changed**: `git diff phase-release-12.2.1 mem1 -- frontend/scripts/build.js` is empty, and its NODE_OPTIONS default is still `--max-old-space-size=2048` (REQ-1772).
- LOC: test 31 added / 3 removed; app code 0; branches added in the test 0.

## Runs (harness: /root/ka/shards.sh sa, private mongod 0.5 GB cache, files.txt = the one test; memwatch on; plus a 1 s sampler)
| Run | Result | memory.current peak | inactive_file at that peak | unreclaimable peak (current − inactive) |
|---|---|---|---|---|
| alone 1 (20:52:44) | 1 passed, 36.9 s | 8,183 MB | 1,808 MB | **6,375 MB** |
| alone 2 (20:53:57) | 1 passed, 35.6 s | 8,127 MB | 1,653 MB | **6,474 MB** |
| alone 3 (20:55:08) | 1 passed, 35.2 s | 8,152 MB | 1,646 MB | **6,506 MB** |
| JRN-1139: inherited `NODE_OPTIONS=--max-old-space-size=1536 GENERATE_SOURCEMAP=true PUBLIC_URL=/inherited` in the parent env | 1 passed, 37.9 s (the inherited values did not reach the build) | – | – | – |
| REQ-1773 mutation demo: the same env, the test copy with `INHERITED = set()` | **1 failed** (as it must): `assert '[build] PUBLIC_URL=/ REACT_APP_BASE_PATH=/' in '…[build] PUBLIC_URL=/inherited …'` | – | – | – |

- memwatch shows no GUARD wait in the window (`evidence/memwatch_window.log`). At the build peak the top RSS was: the build (node) ~2.06 GB, the preview mongod ~0.70 GB, the private mongod ~0.62 GB, the agent plugin uvicorn 0.37 GB, the preview backend 0.19 GB. The rest of "unreclaimable" is the cgroup's active page cache (the build's written output, the mongod files) and the kernel. memory.current touches the 8 GiB ceiling while the page cache is reclaimed; no process was killed.
- The mutant file was a scratch copy (`tests/test_zz_mem1_mutant.py`), removed after the run; `git -C /root/mem1wt status` is clean.

## Full-suite evidence (orchestrator ruling, R1222)
- The finished full sa run on the old 8c1a18c6 counts for MEM1: same test file (byte-equal, GR5), same app tree. It is `/root/mem1/suite_8c1a18c6/`, done at 10:05:41 UTC, 296 files, 4 shards × 1 worker, every shard EXIT 0: **646 + 410 + 551 + 486 = 2,093 passed, 14 skipped, 0 failed** (`evidence/suite_8c1a18c6_summary.txt`). The 12.2.2 release suite re-proves it on the final SHA.

## Quality requirements
| Q | Must | Plan | Measured | Result |
|---|---|---|---|---|
| Q-1692 Build.Memory | 0 failures; peak < 6,656 MB | 0 failures; peak ≤ 4,096 MB | 0 failures; unreclaimable peaks 6,375 / 6,474 / 6,506 MB | **Must PASS** (150 MB margin at the worst run). **Plan MISSED** by ~2.4 GB: the 4,096 MB estimate did not count the two mongods, the agent plugin and the active page cache that share the cgroup |

## Journeys
| JRN | Expected | Seen | Result |
|---|---|---|---|
| JRN-1138 | 3 passes; peaks recorded; build.js unchanged; NODE_OPTIONS default 2048 | 3/3 passed; peaks in the table; build.js diff vs 12.2.1 empty; default 2048 | PASS |
| JRN-1139 | the inherited NODE_OPTIONS / GENERATE_SOURCEMAP=true don't reach the build | passed with them (and PUBLIC_URL=/inherited) set in the parent env: no .map files, the `[build] PUBLIC_URL=/` line present; the mutant without the strip fails | PASS |

## Note for the release gate
- The margin to the shards.sh guard is small (~150 MB at the worst run) with the Expo dev server, the agent plugin and the preview mongod all resident. In full suites the guard runs before each shard, not during the build test, so this test does not trip it. Keep ONE heavy job at a time while it runs.
