# TO2 steps (root decision 2026-12-08 ~18:55: fix test_hub_tiles_tie hidden order dependency, tests/tools only)
- main c985e4f = docs F-121 (root's overview edit) on top of forkpack 6b1e1d3 (HA merged). branch to2 + /root/to2wt.
- before (main tree): import tools.golden -> ModuleNotFoundError _env EXIT 1; test_hub_tiles_tie alone -> 1 failed.
- fix 0c94a73 tools/golden.py: drop top-level 'from _env import', import DEMO_PASSWORD inside dump() and scratch_only in the __main__ dump branch (script-only). +4/-1 LOC, branches 0. ruff: same 5 pre-existing findings as main.
- after: import tools.golden OK EXIT 0; test_hub_tiles_tie + test_a3 harness-refuse (script mode still REFUSED) alone: 2 passed.
- 19:14:31 chain.sh started: full sa+rs 4x1, shuffled seed 5, static. Then MG merge (no runtime file -> no restart needed; golden not imported by server), tag phase-to2-merged, forkpack+bundle, remove /root/to2wt, message root (HA+TO2).
- 21:15:41 TO2 DONE: phase-to2-merged a469c01; docs 69bd383; forkpack fa650cc (816 files, MAIN REBUILD OK); bundle 161 MB; /root/to2wt removed. Main clean. STOPPED — next is root's third e2e owner cycle, then R8 (not started).
