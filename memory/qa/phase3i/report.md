# Phase 3I — Speed everywhere (F-59) · FINAL report (2026-11-21, close-out)

Final code: commit `beedd72`, backend tree **`b5e4819`** (close-out commits `d5da81f…beedd72` on top of the 3I code `7b2a2b5`;
the first pass ended at `913cc23`, this second pass fixed what the replica-set suite and the parity check found). Every heavy run
ran alone, in the background, checkpointed (`closing_final.state`, `closing_v2.state`, driver `run_chunks2.sh` / `run_final.sh` /
`run_tail2.sh` / `run_gates_v2.sh`, log `closeout.log`). §2–§4 were **re-run on the final tree** (`*_v2*` files); the first-pass
figures on `913cc23` are kept for comparison.

## 1 · What the close-out changed

| Change | Why | Where |
|---|---|---|
| **Kept-ready Bills raised** — the last answer per filter set is kept per booking with each booking's *marker* (`ledger_rev`, `money_rev`, `version`, `updated_at`, all in the database). After a save that moved only money figures (receipts, reversals, waivers, refunds…) a server re-reads only the bookings whose marker moved; any other save (bills, bookings, inventory, customers…) or a new day reads everything as before. | Bills raised first-after-save p95 220–248 ms → **68 ms** | `routers/demand_register.py` (`_register_rows`, `_assemble`, `_bridge_parts`), `services/booking_marks.py` |
| **Kept-ready Home ageing** — per-booking ageing bands kept under the booking marker + day; only moved bookings are recomputed. Used by Home, Outstanding, ageing reports alike. | Home month first-after-save 220 ms → **74 ms** | `services/definitions.py::ageing_for_bookings` |
| Home "static" widgets (inventory, construction, pipeline, next milestone) no longer dropped by every local receipt event (key `hstatic:`; the domain stamp already keeps them right on every server). | they were recomputed after every receipt on the writing server | `routers/home_bundle.py` |
| The ledger rebuild moves `ledger_rev` on the booking in the same update that writes the summary (inside the unit of work / ordered writes) — the marker. The nightly in-step check also moves `money_rev` when it repairs a booking, so anything kept for that booking on any server recomputes. | crash-safe / self-repair | `services/ledger.py`, `services/money_snapshot.py` |
| Legacy Home / dashboard: on a new business day, project summaries computed on an earlier day are refreshed before the snapshot is served. | tieout on `kkt_volume` found yesterday's overdue on today's legacy Home (gate finding, fixed) | `services/read_models.py::get_dashboard` |
| **Owner decision A:** Advances report adds an **"Other charges advance"** column; total = Outstanding "advance held". Waiver GST credit is whole rupees (`rupees_whole`), never more than the GST line. Tieout: Advances-total law (3 parts) + "credit notes in whole rupees" law (notes issued before 2026-11-20 are issued documents and keep their paise: 1 on `kkt_medium`, WV-2627-0006). Test `test_account_waiver_on_paid_gst_is_whole_rupees_and_advances_equal_outstanding`. | preview tieout failed since the 03:00 demo refresh: ₹754.50 other-charge advance from an Account waiver on paid GST | `routers/reports.py`, `services/waivers.py`, `tools/tieout.py`, `pages/Reports.jsx` |
| System Health "Report figures" line is written once at start-up on a database the nightly check has not reached yet (preview now shows `Report figures: in step`, 82 checked, 0 differences). | tester visibility | `server.py::_money_snapshots` |
| Engagement drill (JRN-196 / M-12) added to `tools/db_audit_drills.py engagement`. | proof | |
| Server-Timing spans `dreg_read/group/serial`, `hb_*`, `w_<widget>` for the two hot paths. | profiling | |
| **Object-storage put bounded inside the request** — payloads ≤ 16 MB share one deadline (request budget − 8 s); each of the 3 attempts gets an equal slot of what is left for connect *and* read. | `test_upload_magic_bytes` REQUEST_TIMEOUT in the replica-set run: one storage PUT hung; 120 s per attempt > the 60 s request cut-off, so no retry could ever happen. The upload is not in a transaction (not a transaction-mode problem). The storage gateway also takes > 5 s (17–30 s seen) to accept new connections right after a 200 MB upload — a 5 s connect timeout failed there, the slot does not. | `storage.py::_put`; `tests/test_storage_deadline.py` (hung server → 3 attempts inside the budget; connect timeout = the slot) |
| **Resumable upload: storage failure → 502 `STORAGE_ERROR`** (same envelope as document uploads, was a bare 500); the parts are assembled in a worker thread (they were read with blocking network calls on the event loop). | open item of the first pass | `routers/files.py`; `tests/test_upload_storage_errors.py` (unreachable storage → part and complete both 502, proven failing without the fix) |
| **Indexed + hinted "before" snapshot lookup** for flat / project context: `(snapshot_ctx.flat_id, created_at)`, `(snapshot_ctx.project_id, created_at)`. | after-commit lookup walked every company audit row: 2.2 s on preview, 7 s in the replica-set run → journey showed no before/after (`test_connection_matrix_all_green` failed). Now 4 ms, 0 rows examined. | `db.py`, `events.py`, `docs/index_snapshot.json`; `tests/test_index_audit.py::test_snapshot_before_lookup_uses_its_context_index` |
| **CORS deny-by-default** — a foreign origin gets no CORS header at all (Starlette added `Allow-Credentials` / `Expose-Headers` to every response carrying an Origin). | `test_cors_deny` had skipped in every run (it looked for `localhost`, the private backend is `127.0.0.1`); enabled, it exposed the headers | `services/cors.py::DenyByDefaultCORS`, `server.py` |
| **Tieout no longer rebinds its API getter `g()`** in the credit-note loop. | tonight's **scheduled demo refresh (21:30 UTC) failed** with `TypeError: 'int' object is not callable`; manual refresh as-of 2026-11-21 then OK (21:41), tieout 509/509 | `tools/tieout.py`; `tests/test_tieout_no_shadowing.py` (AST guard, fails on the old code) |
| Test isolation (no assertion changed): ETag/304 and byte-identical PDF tests (7), project-statement tie-outs (2) run alone (`load_sensitive`); cover/photos tests share one named lock (`tests/locks.py`); effects / inventory / price-override tests claim flats; 11A money-race tests book their own flat. | each one raced a write on the other xdist worker (block create, ₹1 replay + reversal, manual demand, Own-* flat taken) — found as soon as chunks mixed files differently | tests only |
| Suite driver: `rs_up` used a global `i` and **clobbered the chunk loop index** after every replica-set (re)start — the earlier `suite_rs` chunks ran shifted file slices (the old 958 vs 954 gap). `tests/effects/` (17 ids) was never in any manifest. Scratch replica set had been put on the 9.8 GB `/app` volume and fasserted `OutOfDiskSpace`. All fixed. | evidence integrity | `run_chunks2.sh` |

No owner money rule, booking / allocation / ledger logic, ledger order or on-screen wording changed except the owner-approved Advances column (decision A) and the
whole-rupee GST credit (rule 8).

Equivalence of kept-ready vs from-source: `tests/test_phase3i_kept_ready.py` (receipt + reversal, company + project scope, read on
server A and a second server B, compared field-by-field with a never-before-read filter set; Home ageing total == Σ outstanding from
the database on both servers).

## 2 · Elite performance (scratch copy of `kkt_volume`, 1,500 bookings, 2 workers, cores 0,1, no reload) — final tree

Budget run 3× standalone + 3× with Redis on the final tree (`perf_elite_budget_v2[_2|_3].md`, `perf_elite_budget_v2_redis[ |_2|_3].md`);
50-report run standalone + Redis (`perf_elite_reports_v2_1.md`, `perf_elite_reports_v2_3_redis.md`). Preview mongod at its normal
settings for every measurement.

| Must | Final tree (3 runs, standalone / Redis) | Budget | 913cc23 (first pass) |
|---|---|---|---|
| Home Command Center month, first after a save | p95 **78.8 / 80.5 / 79.3** · Redis 82.3 / 79.7 / 76.9 ms | ≤ 200 (plan ≤ 180) | 74 (Redis 79) |
| Bills raised, first after a save | p95 **72.2 / 74.7 / 73.6** · Redis 72.4 / 74.4 / 73.9 ms | ≤ 200 | 68 (70) |
| Every hot read warm (11 paths) | max p95 34.7 / 35.3 / 33.9 · Redis 33.6 / 35.3 / 34.2 ms (Project list) | ≤ 200 | 32.7 |
| Post payment | p95 **70.7 / 69.7 / 70.4** · Redis 70.7 / 67.0 / 68.9 | ≤ 111 | 67 (71) |
| Create booking | p95 **194.8 / 198.8 / 197.0** · Redis **264.1** / 198.6 / 185.2 | ≤ 259 | 212 (211) |
| Stage complete (33 bookings) | p95 **459.6 / 442.5 / 446.9** · Redis 457.6 / 429.2 / 408.7 | ≤ 526 | 445 (432) |
| 50 reports, first open after a write | **50/50 ≤ 300** both runs, slowest p95 ≈ 234 ms | ≤ 300 | 50/50 |
| 50 reports, repeat | 50/50, max p95 ≤ 19 ms | ≤ 300 | same |
| Initial JS | **112.7 KB gzip** (frontend unchanged since the first pass) | ≤ 250 KB | same |

Create booking with Redis: one run of three was 264.1 ms p95 (that run's p50 was 152.8 vs 127–153 elsewhere, i.e. the whole run was
slower); the two repeats were 198.6 and 185.2. Five of six runs meet ≤ 259; the outlier is listed in §6, not hidden. Note (unchanged):
the very first Bills raised call after a process start (cold, nothing kept) is ~205 ms — the cold "first" column, not first-after-save.

## 3 · Correctness gates — final tree

| Gate | Result | Evidence |
|---|---|---|
| Equivalence `913cc23` (the first-pass gates) vs final: v3 reports + Bills raised (17 filter sets) + Home (5) + Home legacy + Outstanding | **438 vs 438 requests × 3 DBs, 0 differences** (`test_database` copy, `kkt_medium`, `kkt_volume`). First pass: `7b2a2b5` (= 3H) vs `913cc23`, also 0. | `equiv_v2_*.log` (`equiv_final_*.log`) |
| Tieout | preview, `kkt_medium`, `kkt_volume`: **PASS, exit 0**, 0 FAIL rows | `tieout_preview.md`, `tieout_kkt_*.md`, `gate_runs.log` |
| Report tie-outs / As-of replay / exports | exit 0 on preview, medium, volume | `preview_gate_runs.log`, `gate_runs.log` |
| Demo refresh on preview | scheduled 2026-11-21 03:00 IST run **failed** in its tieout step (crash fixed, §1); manual refresh as-of 2026-11-21 **done** 21:41 UTC, tieout inside it passes (509 checks) | `job_runs` DEMO_REFRESH |

## 4 · Two servers — drills (3G race / stale, JRN-188; engagement JRN-196) — final tree

| Drill | Standalone | Standalone + Redis | Replica set (`KKT_TXN_STRICT=1`) | Replica set + Redis |
|---|---|---|---|---|
| Races R1–R10, 20 reps | integrity_bad **0** | 0 | 0 | 0 |
| Stale: 13 surfaces × 3 actions × 10 reps, seconds stale on B | **0.0 s** all | 0.0 s | 0.0 s | 0.0 s |
| Engagement score on B right after stage complete / undo on A | **20/20 identical**, score moved 80× | 20/20 | 20/20 | 20/20 |

Log `drills_v2.log`; JSON `memory/qa/db_audit/drill_{races,stale,engagement}_v2[_rs][_redis].json` (first pass: `*_final*`).

## 5 · Full suite, both modes — final tree `b5e4819`

| Mode | Collected | Passed | Skipped | Failed |
|---|---|---|---|---|
| Standalone | **986** | **980** | 6 | **0** |
| Replica set, `KKT_TXN_STRICT=1` (live multi-document-transaction mode) | **986** | **982** | 4 | **0** |

Every collected id ran in both modes (986 / 986). Chunk logs `chunks2_sa/`, `chunks2_rs/` (21 chunks of 7 files; 200 MB upload,
backup, load test, reseed / refresh files alone with `-n 1`), per-test outcomes compared by `parity.py` → `parity_final.txt`.

**Reused chunks** (owner rule: allowed only if every later commit touched tests / tools / docs the chunk does not import):

| Mode | Results | Ran on tree | Commits after that tree | Justification |
|---|---|---|---|---|
| Standalone | 851 of 986 | `89c447b` (commit `7431fe8`) | test files only: `effects/test_events.py`, `test_phase_n_inventory.py`, `test_prepublish_fixes.py`, `test_phase_11a.py`, `test_phase_m1_followup.py` | every chunk holding one of them re-ran on `b5e4819` (135 results); no other test imports them; no app code changed |
| Replica set | 719 of 986 | `d715f86` (commit `1ac6ac2`) | test files only: the 5 above + `test_phase_n_reports.py`, `test_phase_p.py`, `test_phase_3.py`, `test_phase_1_5.py` | same; 267 results re-ran on `b5e4819` |

`git diff 7431fe8 beedd72 -- backend frontend` and `git diff 1ac6ac2 beedd72 -- backend frontend` touch only `backend/tests/`.
Results from older trees with app-code changes after them (`5c111e7`, `5934d36`, `ba0ce60`, `cb95b7d`, `113c359`) were **all
re-run** (moved aside: `chunks2_*_pre_cors/`, `chunks2_rs/superseded/`). Peak memory: anon ≤ 4.8 GB of the 8 GB pod; the pod
did not restart during the final runs (`mem_trace2.log`, per-chunk `chunks2_*/mem.log`).

**Test-id parity** (`collected_sa.txt` vs `collected_rs.txt`, collected on the final tree): **identical, 986 = 986, 0 differences**.
The earlier 958 vs 954 came from the driver bug (§1): after each replica-set restart a chunk ran a shifted file slice, and
`tests/effects/` was never collected by the manifest. Outcome differences:

| Test id | Standalone | Replica set | Why / counterpart |
|---|---|---|---|
| `test_phase3i_txn_money_rev.py::test_bill_write_in_transaction_keeps_money_rev_consistent[True]` | skipped (no transactions on a standalone) | passed | commit path of a bill write inside a real transaction. Standalone counterpart (ordered writes, same `money_rev` law): `test_phase3i_money_snapshot.py` (due-date / reminder writes move `money_rev` and the snapshot invalidates) |
| `…[False]` | skipped | passed | rollback path: an aborted transaction leaves `money_rev` and the snapshot untouched. Standalone has no rollback; its counterpart is the in-step repair: `test_phase3i_money_snapshot.py` + the nightly in-step check moving `money_rev` (§1) |
| `test_story_headline.py` ×3 | skipped | skipped | pinned to the story dataset **as of 2026-10-26** (`memory/qa/story/headline_numbers.json`); preview is refreshed nightly (now as-of 2026-11-21). Same in both modes — see §6 |
| `test_memory_scale.py::test_idle_rss_on_kkt_scale_under_limit` | skipped | skipped | needs the `kkt_scale` dataset, not present on this pod. Same in both modes — see §6 |

## 6 · Open (honest)

1. **Create booking with Redis, one run of three at 264.1 ms p95** (Must ≤ 259); repeats 198.6 / 185.2, standalone 194.8–198.8.
   Treated as run noise (that whole run was slower), not a regression — but it is one red number in six.
2. **4 tests skip in both modes** (environment, not 3I): story headline ×3 need the 2026-10-26 story snapshot, memory-scale needs
   `kkt_scale`. Not run in this close-out.
3. **Object storage after a large upload**: the gateway does not accept new connections for ~17–30 s after a 200 MB upload;
   requests now ride it out inside their budget (and fail cleanly with 502 `STORAGE_ERROR` if it lasts beyond), but the
   cause is outside the app. A pooled keep-alive session would avoid the new connects — not done (not a 3I Must).
4. Load test / soak figures are from the 2026-11-19 runs (`perf_load_*`); not repeated on the final tree.
5. Disk: `/app` is a 9.8 GB volume shared with the preview mongod. Freed 1,594 MB (3,029 → 4,623 MB free; 1.7 GB while the
   scratch replica set sat there): archives of dropped scratch DBs (`kkt_eq_a/b`, `kkt_prof`, `kkt_snap_scratch`,
   `test_database_migtest`, `kkt_test`) and a stale 2026-10-28 `node_modules` copy **moved to /tmp** (gone at the next pod
   restart), 111 test logs older than a day packed into `test_logs/old_logs_until_20261119.tar.gz`, `mongodb.out.log.1` gzipped
   (`disk_cleanup.log`). Preview DB, its backups, `kkt_medium` / `kkt_volume` and their backups untouched. Now ~4.7 GB free —
   enough for the Phase 3J full backup (a preview archive is ~85 MB). `.pre3g/` (307 MB, tracked, old snapshot) left as is.
6. Preview mongod runtime settings used during the suites (cache 1.5 GB, aggressive decommit) are **restored** (3,584 MB, 0).
