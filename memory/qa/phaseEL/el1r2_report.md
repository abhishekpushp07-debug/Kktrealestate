# EL1-r2 — the lock set never goes back to an old state (R10.2)

Branch `el1r2` from `main` 4a4e0b8 (R10.1 + AP-docs). App commit `4cc27ee`.

## Why
The diagnosis for iteration_82 (test-only: TS7101 never got 409) turned up a small KKT-only race. In
`services/company_home.lock_loop` (2 s) and `refresh_modes` (5 s), a read of the locked companies that started
**before** a lock or unlock in the same worker could finish **after** it and write the old state back.
KKT could then show as locked (or unlocked) for up to 2 s after the change. It never touched other companies.

## Fix
- `core/company_scope.py`: `LOCK_GEN` counter. `set_locked(cid, on)` changes `LOCKED` and adds 1 to the counter.
  `apply_locked(ids, gen)` replaces `LOCKED` only if the counter is still what it was when the read began.
- `services/emergency_lock.py`: `lock` and `unlock` call `cs.set_locked(...)`; no direct `LOCKED.add/discard` is left.
- `services/company_home.py`: the new `refresh_locked()` (one `lock_loop` tick) and `refresh_modes()` both take the
  counter before their read and apply through `apply_locked`.
- Other workers made no change themselves, so their next read (begun after the DB write) is applied as it is
  (≤ 2 s, Q-317 unchanged).

## Tests first — `tests/test_el1r2_lock_race.py`
Forced interleave: a read begins holding the old state, then the lock/unlock happens (DB write + `set_locked`),
then the read finishes.
- `test_stale_read_cannot_undo_a_lock[refresh_locked|refresh_modes]`
- `test_stale_read_cannot_undo_an_unlock[refresh_locked|refresh_modes]`
- `test_other_process_takes_the_new_state_on_its_next_read`
- `test_el_lock_and_unlock_use_the_counter`

Before the fix (counter check off): **4 failed, 2 passed** — the 4 interleave tests. After: **6 passed**.

## Tester files (tests only)
- `e1_tests/conftest.py`: every `test_tscheck_el*.py` item gets `xdist_group("el")`, and an autouse exclusive
  file lock (`/tmp/kkt_e1_el_tests.lock`). With the fixed `-n 2 --dist loadscope` (pytest.ini untouched), the
  EL files still go to either worker, but now run one at a time. No other test's distribution changes.
- `test_tscheck_el6_other_companies.py`: inside the locked window, after TS7101's two code tries, KKT's admin
  sign-in must still answer **409 LOCKED** (so TS7101's 10-digit try did not unlock KKT). After KKT's own unlock,
  the original check stays: admin `/auth/me` 200 (so TS7101's 6-digit try did not lock it again).
- Proof: all 7 EL tester files with the default `-n 2`: **7 passed** (93.8 s). Then el3 + el4 + el6 together:
  **3 passed** (before this change the same three failed 2 out of 2 times). The wrong tries these runs added
  (3) were removed afterwards. End state: 0 locked, 0 device blocks, no throttle state.

## Gate
- Changed-module tests (el1r2 race, el1, el2 screens, mc1 lock, mc2 company) in a private lab:
  **47 passed, 2 warnings**.
- ONE sa (4 shards × -n 1, private lab) on 4cc27ee: 501 passed · 367 passed, 8 skipped · 490 passed, 1 failed · 346 passed, 6 skipped, 1 failed.
  - shard 3: `test_ci_build.py`. The worktree had no `frontend/node_modules` (craco missing), so it's an environment problem; node_modules is now linked.
  - shard 4 (and static): `test_format_gate.py`. The new race test needed `ruff format` (f441b7d).
  - Rerun on f441b7d: static (7 files) + `test_ci_build.py` → **54 passed, 2 warnings**.
- Details: `el1r2/gate.txt`. The diagnosis lab scripts are `el1r2/overlap.py` and `el1r2/repro.py`.
- App tip f441b7d. Docs/evidence commit follows.
