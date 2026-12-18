# Phase TO2 — test tools import cleanly in any order (F-121)

The problem was found during the HA full suites and ruled on by root: it is fixed in its own pocket, not inside HA.

## Cause
- `tools/golden.py` did `from _env import DEMO_PASSWORD, scratch_only` at the top of the file. That works when the file runs as a script, because `tools/` is then `sys.path[0]`.
- `tests/test_hub_tiles_tie.py` imports `tools.hub_tieout`, which imports `tools.golden` for `SCREENS`. That import worked only when an earlier test in the same worker had already put `tools/` on `sys.path`.
- So the test had a hidden order dependency. It surfaced in the HA shard_4 because HA's new test file shifted the shard split.

## Fix (tests/tools only; no runtime file)
- `tools/golden.py`: the top-level `_env` import is gone.
- `DEMO_PASSWORD` is now imported inside `dump()`.
- `scratch_only` is now imported in the `__main__` dump branch.
- Both paths are script-only, so `import tools.golden` (which needs only `SCREENS` etc.) no longer needs `_env`.
- **LOC:** +4 / −1. **Branches:** +0 / −0. No new abstraction.
- **Ruff:** the same 5 findings main already has; none new.

Rejected alternative: a `sys.path` insert at the top of the file. It needs a `noqa: E402`.

## Proof
| check | before (main) | after (to2) |
|---|---|---|
| `python -c "import tools.golden"` from backend/ | `ModuleNotFoundError: No module named '_env'`, EXIT 1 | import ok, EXIT 0 |
| `test_hub_tiles_tie` alone | 1 failed | passed |
| script mode still refuses a preview DB (`test_a3_status::test_harness_probes_refuse_the_preview_api_and_db`) | – | passed |
| full sa 4×1 | (HA run: 1 failed in shard_4) | **1654 passed, 0 failed** |
| full rs 4×1 | (HA run: 1 failed in shard_4) | **1656 passed, 0 failed** |
| shuffled (seed 5, one shard) | – | **1653 passed, 15 skipped, 0 failed** |
| static / format / round3 / error registry / hub tie / a3 | – | 47 passed |

Evidence: `evidence/` (import before/after, alone before/after, suites).

## Note for root (not changed)
`tests/test_r1_screens.py` is part of every full suite since R1. It opens a Chromium browser on the **preview URL** (`/app/frontend/.env`) and logs in as admin@kkt.in. Its docstring says it only reads.

This sits uneasily with the standing rule against builder browser logins on preview. I am only raising it here; the suite was left as is.

## Merge (MG method)
`pre-merge-to2` = c985e4f. `git merge --no-ff to2` → **a469c01**, tagged `phase-to2-merged`.
- No conflicts, no dependency changes, 0 frontend files, **0 runtime files**.
- **No manual restart.** The preview backend runs `uvicorn --reload`, so the changed `backend/tools/golden.py` triggered a hot reload by itself. Health shows build a469c01 with start-up done, and openapi returns 200.
- **DB diff pre → post:** `speed_samples` +1 only, which is that reload's boot sample. SERVED == FRESH.
- **Own + static tests:** 47/47 in both sa and rs. Isolation: PASS, 0 5xx. Gate output: `evidence/merge_gate.txt`.
