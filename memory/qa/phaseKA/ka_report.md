# Phase KA report: no dropped calls (uvicorn 0.25.0 → 0.27.1)

Builder E1, 2026-12-07. Brief: `memory/product/phaseKA/requirement.md` (incl. the fork-#4 addendum) and `journeys.md`.

- Branch `ka` = oa2 (phase-oa2-r1 99c8f00, already carries TF, so no rebase) + `0c12f10` (the pin change and the regression test) + this report.
- Worktree `/root/kawt` (sparse like oa2wt).
- Lab install: `/var/lib/kkt_lab/ka_venv`.
  - It is a `cp -a` of the preview's `/root/.venv` with only uvicorn moved to 0.27.1.
  - It sits on overlay, so `/root` disk is not used.
  - The preview's `/root/.venv` was never changed and is still uvicorn 0.25.0.
- Throwaway 0.25.0 install: `/var/lib/kkt_lab/ka_u025` (`pip install --target`, used through PYTHONPATH).
- Lab rules kept throughout:
  - Private overlay mongod copies only; never `test_database` or KKT on the preview.
  - At most 4 workers; port 8095 untouched; no preview restart; no test data.
- Evidence is in `memory/qa/phaseKA/evidence/`. Scripts are in `evidence/scripts/`; `/root/ka/steps.md` holds the full log.

## The change
`backend/requirements.txt`: `uvicorn==0.25.0` → `uvicorn==0.27.1`. That is the only app-side change.

- **No other move.** uvicorn 0.27.1 needs `click>=7.0` and `h11>=0.8`; its `[standard]` extras need `httptools>=0.5.0` and others. The current pins already satisfy all of these: fastapi 0.110.1, starlette 0.37.2, click 8.5.0, h11 0.16.0, httptools 0.9.0. Source: `uvicorn_0271_requires.txt`.
- **`pip check`:** clean before and after (`pipcheck_before.txt`, `pipcheck_after.txt`).
- **Freeze:** the venv's `pip freeze` changes by the uvicorn line only (`freeze_diff.txt`) and then equals requirements.txt exactly (`req_eq_freeze.txt`).
- **Pre-existing resolver quirk, unrelated to KA:** `pip install --dry-run -r requirements.txt` stops with ResolutionImpossible: emergentintegrations 0.2.2 wants litellm by URL, while `litellm==1.80.0` is pinned. The parent's requirements.txt (uvicorn 0.25.0) fails in exactly the same way (`dry_parent_excerpt.txt`, `dry_parent_rc.txt`).
- **Version choice:** 0.27.1 is the first release with encode/uvicorn#2243. It closes the drop on the default "auto" implementation, which is httptools (JRN-693), so no later version was needed.

## Journeys
| JRN | Result | Evidence |
|---|---|---|
| JRN-693 | **PASS.** Regression test `backend/tests/test_ka_keepalive.py`: a real uvicorn subprocess on a free lab port (never 8001 or 8095), auto = httptools (asserted), default keep-alive. It sends a quick request, then a ~6 s request on the same connection. **uvicorn 0.25.0 (throwaway): FAIL 2/2**, "the 6 s call got no response (closed after 5050 ms)". **uvicorn 0.27.1 (ka venv): PASS 2/2** (200, ~6.0 s). The test runs whatever uvicorn is installed, so after the merge it passes on the preview. | `evidence/j693/` |
| JRN-694 | **PASS.** Overload ×3 on 1 worker, fresh kkt_volume copy each run: 0 dropped, 0 × 5xx, only 200 and 429. All 36 of the 429s were SLOW_DOWN with Retry-After. Some of those calls waited up to 5322 ms in the line (over the 5 s keep-alive) and still got their answer. 0 "No response returned" in the server logs. | `runs/ov_summary.txt`, `runs/ov_w1_run*.json` |
| JRN-695 | **PASS.** The same ×3 on 2 workers: 0 dropped, 0 × 5xx, all 200 (no 429 needed), 0 "No response returned". | `runs/ov_w2_run*.json` |
| JRN-696 | **PASS.** Staff loop (Home, Bookings, Receipts, a website report) during all 6 runs: 5562 website calls, all 2xx, 0 × 429. | `runs/ov_summary.txt` |
| JRN-697 | **PASS.** Speed vs phase-oa2-r1, interleaved ×3 (`r3_speed_ab.py`, 24 alternating rounds × 10 users). The oa2-r1 arm ran on the preview python (uvicorn 0.25.0) and the ka arm on the ka venv (0.27.1), through `evidence/scripts/arm.py`. No route was over +15 % in 2 of 3 runs. Q-252 on 1 worker: ka 13.0 / 13.0 / 11.1 % against oa2-r1 14.1 / 10.8 / 13.5 / 14.4 %; every run is ≤ +15 %. | `runs/speed_summary.txt`, `runs/q252_summary.txt` |
| JRN-698 | **PASS for KA, with one pre-existing finding.** Full suites, 4 shards × 1 worker. **sa:** 1624 passed, 3 failed. **rs:** 1626 passed, 3 failed. The 3 failures are identical in both modes and also fail in the same way on phase-oa2-r1 (control: shard 1 on /root/oa2wt with the preview python, sa and rs, same 3 failures). So KA adds 0 failures. Details are below the tables. | `evidence/suites/` |
| JRN-699 | **PASS.** Live-like boot on kkt_r5_src (`bk2_boot.py`): this build (ka, 0.27.1) booted in 7.3 s and R7 live (0.25.0) in 14.5 s. 0 unintended writes; the writes are the expected OA2 list only (ownerapp.phone.link permission, Super Admin gains it, empty owner_app_links + indexes). Booking numbers are unchanged, Q-96 is identical and the KKT surfaces have 0 non-200. Every field equals the accepted phase-oa2-r1 boot (`boot_vs_oa2r1.txt`). The tool's strict PASS flag is false here exactly as it was in the oa2-r1 gate, only because of the expected `/api/roles` Super Admin diff. Production-style start (ka venv, 1 worker, no reload, `ERP_PUBLIC_URL=https://billpe.com`, kkt_r5_src copy): `/api/health` "ok" after 9.2 s, `/api/openapi.json` 200 (744 KB), 0 startup errors. The only traceback in the log is passlib's "(trapped) error reading bcrypt version", which the preview's own log also shows. | `runs/boot.json`, `runs/boot_vs_oa2r1.txt`, `runs/prodboot.txt` |
| JRN-700 | **PASS.** `git diff oa2 ka`: `backend/requirements.txt` (the uvicorn line only), `backend/tests/test_ka_keepalive.py`, and this report with its evidence under `memory/qa/phaseKA/`. | `jrn700_diff_vs_oa2.txt` |

**JRN-698 failure details:**
- **`test_mc1_company_lock::test_observe_changes_nothing_and_records` and `::test_runtime_sweep_unlocks_restamps_and_relocks`:** these fail only in the shard-1 run order. They pass alone, 2/2 on ka and on oa2-r1, so they are order-dependent and not caused by KA.
- **`test_static_gates::test_ruff_undefined_unused_bugbear_whole_backend`:** deterministic. B023 at `backend/tools/lab/oa2r1_lab.py:130`: a lambda binds the loop variable `key`. That line was added by oa2-r1 commit ed64d31, and the test fails on phase-oa2-r1 itself.
  - It will fail on main after the oa2 merge.
  - KA leaves it alone (REQ-1211 / JRN-700), so it needs an orchestrator decision: a one-line fix on oa2, or at the merge.
- **TF-fixed tests:** `test_format_gate` and round3 D4 pass in both modes.
- **Voided first sa run:** my side runs shared test port 8091 and killed that run's shard 3. It is kept as `suites/full_sa_VOID_port_clash.txt`, and the counted sa run was a complete rerun.

## Quality
| Q | Must | Result |
|---|---|---|
| Q-265 dropped calls | 0 in all 6 runs | **0 / 0 / 0 (1 worker), 0 / 0 / 0 (2 workers)**: met |
| Q-266 5xx; bad 429; website non-2xx | 0 / 0 / 0 | **0 / 0 / 0** in all 6 runs: met |
| Q-267 speed | no route over +15 % in 2 of 3 runs; Q-252 ≤ +15 % | **met.** Mean p95 change per route over the 3 runs: bookings list −1.1, booking detail +0.6, project page +1.5, inventory grid −5.6, Home +1.5, reports hub +3.2, booking wizard grid +8.7 (+23.2 in run 1 only, then +1.1 and +1.9), sign-in +0.6 %. Q-252 max 13.0 % (oa2-r1 max 14.4 %). Plan (within ±5 %): met for the run means of 7 of 8 routes. Single runs vary in both directions: booking detail +9.0 / −7.9, inventory grid −17.0. |
| Q-268 suite failures | 0 (§8 flakes rerun alone) | **KA adds 0 failures** (control proves the 3 are inherited from phase-oa2-r1). Strictly, the Must is **not met on the stack** because of the inherited deterministic B023 static-gate failure. This is reported to the orchestrator; KA does not change it. |
| Q-269 live-like boot | 0 errors; writes = the expected OA2 list | **met** (identical to the accepted phase-oa2-r1 boot) |

## Trial merge (throwaway, not a real merge)
`ka` + `cm` in a detached worktree `/var/lib/kkt_lab/ka_mergewt`: `git merge --no-ff cm` merged **conflict-free**.

- Compared with ka, the only non-memory changes are cm's 2 files (`backend/services/read_models.py` and `backend/tests/test_cm_read_model_owner.py`).
- Tests on the merged tree with the ka venv: KA + CM + flush_lease + BK2/OA1/OA2/OA2-r1 own tests gave **51 passed in sa and 51 passed in rs** (`suites/trial_merge_*.txt`).
- No real merge was started.
