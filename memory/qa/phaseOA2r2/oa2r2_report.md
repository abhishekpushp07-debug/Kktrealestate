# Phase OA2-r2 report: stack gate fixes

Builder E1, 2026-12-07. Brief: `memory/product/phaseOA2r2/`. Evidence: `memory/qa/phaseOA2r2/evidence/`.

| Item | Value |
|---|---|
| Branch oa2 | phase-oa2-r1 99c8f00 + `eea2a33` (a) + `8a83525` (b) |
| Tag phase-oa2-r2 | 8a9eaf4 → 8a83525 |
| Branch ka | rebased onto it: `c266261` (uvicorn 0.27.1 + test_ka_keepalive) + `bb2d44d` (KA report) |
| Tag phase-ka-r1 | 7de3d6c → bb2d44d |
| This report | its own commit on ka, after the tag |
| Old tags | phase-oa2-r1 and phase-ka kept |
| cm | untouched (555746e) |

Lab rules held:
- private overlay mongod copies only; never `test_database` or KKT on the preview;
- at most 4 workers; port 8095 untouched;
- one run at a time, so nothing else used test port 8091 while shards ran;
- no test data and no preview restart.

## (a) B023: `backend/tools/lab/oa2r1_lab.py:130`
The change is `me = lambda s: … key …` → `me = lambda s, key=key: …`.
- No new noqa and no rule exclusion. The line's existing `# noqa: E731` (lambda assignment) is unchanged.
- **Behaviour is identical (REQ-1268).** `me` is created inside the `for label, (body, code) in …` loop, and it is only called inside that same iteration (the `[me(s).status_code for s in (sa, sb, sa, sb)]` list right after it). So the late-bound `key` and the default-bound `key` are always the same value. The default only makes the binding explicit for the linter.
- The static gate passes on the new oa2 tip and on the rebased ka (`gates/g_static_oa2.txt`, `gates/g_static_ka.txt`).

## (b) The two test_mc1_company_lock fails in shard-1 order

**Bisect.** I used a lab-only probe (`scripts/probe_mc1.py.txt`; never committed, removed from the tree) that records the lock state the next test inherits. Shard 1 is the 16 files before mc1, in shard order. The outputs are in `bisect/`.

| Files run before the probe | Lock state |
|---|---|
| 1–8 | clean (`b_h1`) |
| 9–16 | loaded (`b_h2`) |
| 9–12 | clean (`b_q3`) |
| 13–16 | loaded (`b_q4`) |
| 13, 15, 16 singly | clean |
| **14 = `tests/test_index_audit.py`** singly | **loaded** (`b_s14`) |

**Minimal failing order** (`-n 0`, exact order): `test_index_audit.py::test_query_uses_index[bookings by block]` → `test_mc1_company_lock.py::test_observe_changes_nothing_and_records`, `::test_runtime_sweep_unlocks_restamps_and_relocks`.
- It FAILS 2/2 on the old code, both on phase-oa2-r1 (`b_min_t0`) and on main (`b_min_main`).
- `[customers list]` (whose filter carries `company_id`) does not pollute (`b_min1k`).
- Under xdist `--dist loadscope`, a bigger module runs first. That is why the order only arises when index_audit and mc1 share a shard.

**Leftover state (REQ-1269).** It is held in the module globals of `core.company_scope`.
- `test_index_audit` is the first test in that process to run an unscoped guarded query (bookings filtered without `company_id`). That calls `_cid()` → `_boot()`, which is the MC1d stand-alone load: a process the server did not start loads the lock the way a server worker has it.
- The load leaves behind:
  - `BOOT.done = True`;
  - `MODES` = 112 collections on `enforce`, including bookings and ledger_entries;
  - `STAMP.on = True`;
  - `HOME`/`DEFAULT` = the lab copy's home company.
- mc1's `_modes` fixture snapshots and restores these globals, but it did not reset them. So:
  - `test_observe…` ran with bookings on enforce and saw 1 of 2 rows;
  - `test_runtime_sweep…` stamped under the lab HOME and found 0 hidden rows instead of 1.
- Nothing else was involved: not DB rows or settings, contextvars, env, a monkeypatch or a background task.

**Why main is green.** These are R7 files, unchanged since cd3112c. On main the round-robin split puts index_audit in shard 1 and mc1 in shard 4. The stack's extra test files move mc1 into shard 1, after index_audit.

**Decision: b-T, a test-isolation fix in the test that owns the isolation (REQ-1270).**
- `_boot()` is designed, documented app behaviour: once per process.
- test_index_audit is not wrong to trigger it. Any first unscoped in-process query in any test would do the same, and resetting it there would leave later tests in that process with a half-booted lock.
- The mc1 tests state that they "drive the lock by hand", so their fixture must start from a known lock.
- The fix in `tests/test_mc1_company_lock.py` `_modes`: after the snapshot it sets `MODES.clear()`, `STAMP.on=False`, `HOME.id=None` (plus the existing `BOOT.done=True`, `DEFAULT.id=None`). That is exactly the import-time state the tests see when they run alone. The restore after `yield` is unchanged, and no assert or check was touched.
- **The owning file is an R7 file, outside the stack files.** Per the brief it is committed on oa2 as its own commit, `8a83525`.

**After the fix.**
- Minimal order: 3/3 on oa2 (`b_min_after`), and 3/3 on the rebased ka in sa and rs (`gates/g_min_after_*`).
- mc1 alone: 8/8 (`b_mc1_alone_after`).
- index_audit then mc1: 51/51 (`b_pair_after`).

## Journeys
| JRN | Result |
|---|---|
| JRN-735 | **PASS.** B023 fixed with no noqa and no exclusion. The static and format gates pass on the oa2 tip (10 passed) and on ka (static + format + round3 + keepalive, 38 passed). |
| JRN-736 | **PASS.** Polluter `test_index_audit.py` (`[bookings by block]`) and the leftover `core.company_scope` lock globals are named. The minimal order is given above. |
| JRN-737 | **PASS.** The minimal order FAILS before (phase-oa2-r1 and main) and PASSES after (sa + rs). Shard 1 in its exact order ×3 on the rebased ka: 402 / 404 / 402 passed, 0 failed (`gates/g_shard1_*`; runs 1 and 3 sa, run 2 rs). |
| JRN-738 | **PASS.** Full suites on the rebased ka, 4 shards × 1 worker, ka venv: **sa 1627 passed, 0 failed; rs 1629 passed, 0 failed** (`suites/`). The §8 load flakes a3 and b2 did not appear, so there was nothing to rerun. Static gates, format_gate and round3 are green. |
| JRN-739 | **PASS.** Trial merge of cm onto the rebased ka (`/var/lib/kkt_lab/r2_mergewt`, ff731de): conflict-free, and the non-memory delta is cm's 2 files only. The 10 test files run (KA, CM, flush_lease, BK2/OA0/OA1/OA2/OA2-r1 own, mc1, static gates) gave **63 passed in sa and 63 passed in rs**. The worktree was removed afterwards. |

## Quality
| Q | Must | Result |
|---|---|---|
| Q-286 Gates.StackGreen | full suites sa + rs 0 failures; static/format/round3 green | **met**: sa 1627/0, rs 1629/0, gates green |
| Q-287 Gates.RebaseExact | rebased ka tree = new oa2 tree + exactly the old KA diff | **met**: across 6451 files compared, 0 paths differ. The 76 old KA paths do not overlap the 2 oa2-r2 paths (`q287_proof.txt`). |

**REQ-1273.** The only app-side files changed are the 2 named fixes. cm is byte-identical.
