# Phase CM diagnosis: why the connection matrix goes red when run alone (2026-12-06)

**Cause class: A (app freshness). The read model can MISS a booking.** Per REQ-1255 the pocket stops here: no app code was changed. A fix is proposed in §6 for the orchestrator to decide.

In one line: every 60 s the per-company read-model sweep runs `flush()` once per company, inside that company's context, but `flush()` takes the process-wide dirty set. When the sweep reaches another company (for example "tscheck Alpha Builders") while a KKT write's marks are still waiting in their 2 s debounce, that company's flush takes the KKT scopes. It cannot see them (company lock), so nothing is refreshed. Then it deletes the KKT marks anyway. KKT's Home and tower/project counters then keep the old figures until the next write to the same tower or project. The matrix's own setup booking is a victim of this. No other writer is involved.

Scope: diagnosis only. Main tree /app at 8be5e32 (test files = cd3112c), private overlay mongod with a fresh `kkt_oa2_src` copy per run, test backend on :8091, 1 worker. test_database and KKT on preview were never touched. Tracked files are unchanged: `git status` shows only this new folder (REQ-1256). After every run `memory/qa/phase2/connection_matrix.md` was restored with `git checkout`. Instruments (all untracked, in /root/cm, copies in `evidence/`):
- `cm_rec.py`: pytest plugin, client timeline;
- `sitecustomize.py`: in-memory wrappers in the test backend for read_models / read_model_state / ttlcache, with company context;
- `test_cm_fresh.py`: freshness probe;
- `repro.py` + `repro.sh`: deterministic in-process repro.

## 1. JRN-724: the extra booking, on the run's timeline (REQ-1251, REQ-1252)
Red run **t1_sa** (sa, main): the same signature as TF, "stage complete → bills" × home_widgets / home_trends / status_counters, bookings 95→96, agreement 62249400000→62669400000, available 173→172 (`evidence/t1_sa_result.txt`).

The extra booking:

| Field | Value |
|---|---|
| id | `ba7f2a0c-9ab3-41fd-bfa3-6164ff2de769`, **BK-2627-3385** |
| created_at | 2026-12-06T20:40:47.722 UTC |
| created_by | `339d6c4e…`, the test session's admin (`admin_headers`) |
| remarks | "connection matrix" |
| flat | `4f066961…` in tower Own-T8F4945, Shree Ganesh Heights |
| agreement | ₹42 L (420000000 paise) |
| lead | walk-in `6f298e38…` |

It is **the "stage complete → bills" cell's own setup booking** (`_stage_setup` → `World.book()`). All 26 bookings created in the run are matrix setup bookings (`evidence/t1_sa_bookings_created.json`). No job, sweep or seed wrote a booking, so the cause is **not B**.

Timeline (t = s since run start; from `evidence/t1_sa_timeline.jsonl`):

| t | Event | Home bookings | DB live bookings |
|---|---|---|---|
| 76.8 | receipt reversal setup books BK-3384 | | 150 |
| 77.5 / 82.4 | its baseline reads | 95 (includes BK-3384) | 150 |
| 84.0 | receipt reversal after-read | 95 | 150 |
| **84.9** | **stage complete setup books BK-3385** (POST 204 ms) | | **151** |
| 85.4 | `_settled`: after-commit drain → `{"pending":0}` | | |
| 85.6 | baseline read #1 (27 ms, served from the snapshot) | **95, stale** | 151 |
| 90.55 | baseline read #2 (9 ms) → "two equal reads" → settled | **95, stale** | 151 |
| 91.5–91.8 | act: POST construction/stage (the same tower and project) | | 151 |
| 92.8 → 96.7 | after-reads (13 polls) | **96** | 151 |

In every other cell of t1, Home already showed that cell's setup booking at the first baseline read. Only this cell's booking was not on Home for 5.7 s and more. It appeared only after the act wrote to the same tower and project.

**Which background job:** the read-model sweep, `services/read_models.py` `sweep_loop` → `company_home.each_company("read_model_sweep", _sweep_once)` → `flush()`, once per company, every 60 s (leader only).
- Its timing matches the red cells. In the traced runs t7–t10, the sweep starts at **run + 83–84 s, + 144 s and + 205 s**: during "stage complete → bills" (setup or baseline), "agreement revision" (baseline) and "lead → visit → booking". These are exactly the failing cells:
  - stage complete: TF ×5, CM t1;
  - agreement revision: the pre-TF control 2_sa;
  - the full_rs "payment UPI" failure falls at another offset inside the full suite.
- The theft caught in a trace (t7_sa, `evidence/t7_sa_server_trace_window.jsonl`):
  - A KKT `POST /api/leads` marked project `8e4ef80c` (Shree Ganesh Heights) at -0.08 s.
  - At 0.000 the sweep's flush ran in company **`fe19dbe9` (tscheck Alpha Builders)** and took that KKT project out of the shared dirty set.
  - `refresh_project(8e4ef80c)` returned **None**: the project is invisible in that company's scope.
  - `read_model_state.clear` then **deleted the KKT mark** (the `read_model_marks` collection is not company-scoped).
  - In t7 the mark was only a lead (no booking figure moved), so the run stayed green. In t1 the marks taken were the setup booking's.
- Correlation: in the traced runs, a foreign-company flush that held KKT scopes happened 1 time in 4 runs (t7), and it was harmless. In t8, t9 and t10 there were 0 such flushes, and all 3 were green (`evidence/foreign_flushes.txt`).

**Deterministic repro** (`evidence/repro.json`, its own mongod, lab copy, in-process): one write (an Available flat set to Blocked) + exactly the marks `_on_change` makes; then `flush()` in a given company context; then wait 3 s for the debounced task.

| Flush runs in | Home available (before → after, expected) | Block summary vs truth | Marks left | shared_pending | Result |
|---|---|---|---|---|---|
| OTHER company (tscheck Alpha) | 149 → **149** (expected 148) | **48 vs 47** | 0 | False | **stale** |
| KKT (control) | 149 → 148 (expected 148) | 47 vs 47 | 0 | False | fresh |
| OTHER company again | 148 → **148** (expected 147) | **47 vs 46** | 0 | False | **stale** |

After the foreign-context flush nothing is left pending, so every reader serves the stale snapshot and no later flush will fix it.

## 2. JRN-725: freshness when the sweep does NOT collide (REQ-1253, Q-281)
20 trials per mode. Each trial: drain after-commit work, wait 4 s, make warm reads (as the matrix does), then one booking the way `World.book()` makes it. The probe then polls home_widgets (`/dashboard/home` + `/dashboard/widgets`), home_trends (`/trends`) and status_counters (`/blocks/{id}/summary`, `/projects/{id}/summary`) every 0.1 s. Times are ms from the POST's response (commit) to the first read that shows +1. Every surface showed the booking **on its first read**, so these numbers are the read latency of that first poll. The real lag is ≤ these numbers.

| Surface | sa p50 | sa p95 | sa max | rs p50 | rs p95 | rs max |
|---|---|---|---|---|---|---|
| home_widgets | 152 | 170 | 211 | 166 | 180 | 227 |
| home_trends | 187 | 209 | 265 | 204 | 218 | 265 |
| status_counters (tower) | 222 | 244 | 300 | 244 | 260 | 307 |
| status_counters (project) | 256 | 278 | 339 | 281 | 323 | 347 |
| missed (cap 60 s) | 0 / 20 | | | 0 / 20 | | |

Server side, from the trace (`evidence/freshness_server_timings.txt`):

| Measure | sa | rs |
|---|---|---|
| Commit → debounced flush start, p50 / p95 / max (≈ the 2 s debounce from the first mark) | 1829 / 1835 / 1837 ms | 1776 / 1796 / 1799 ms |
| Flush duration p50 / max | 231 / 271 ms | 264 / 281 ms |
| After-commit tasks in flight at commit (max) | 4 | 4 |
| After-commit lanes queued behind (max) | 0 | 0 |
| Sweep flushes during the probe | 9 | 9 |
| Foreign-context flushes holding KKT scopes | 0 | 0 |

During the debounce the marks are pending, so every reader computes from source (`get_dashboard` → `shared_pending`). That is why the normal path is fresh within 0.35 s.

**Q-281 on the normal path: p95 ≤ 323 ms, Must ≤ 5000 met, Plan ≤ 2000 met.** But Q-281's scale includes "or the read model can miss it", and §1 shows that it can: when the sweep collides, the booking is missed and the figures stay stale with no bound, until another write to the same tower or project. For projects there is also a ≤ 10-minute sweep refresh of stale project summaries. **Tower (block) summaries have no such refresh.** **So class A.**

## 3. Why `_settled` returns before the setup's booking is visible
- `_settled` = drain the after-commit queue (audit snapshots, PDFs), then read every surface until two reads 3.5 s apart are equal (30 s cap).
- The drain does not wait for the read-model flush; it only waits for after-commit tasks (`pending: 0` in t1). That is fine on the normal path, because pending marks make readers compute from source.
- After a foreign-company flush has deleted the marks:
  - nothing is pending;
  - the snapshot is stale;
  - every read returns the same stale value.
- So "two equal reads" is true at once, and the baseline is stale. The harness rule is not what is wrong: no amount of waiting would show the booking. Only the act, which writes to the same tower/project and makes a fresh mark, brings it in, and the matrix then counts it as the act's change.

**sa vs rs:**
- There is no change-stream or other mode-specific read-model path. A grep finds no `.watch()` on collections. The event bus is the in-process publish in `events.py`; marks live in `read_model_marks`. Both modes use exactly the same code.
- The difference is timing only. A collision needs a booking's marks to sit in the 2 s debounce window at the moment the sweep reaches a non-KKT company. Each run starts at a fixed offset from the server start, and the sweep runs every 60 s, so the collision lands in the same cells run after run. Small timing shifts decide whether it hits:
  - rs requests and flushes are slower;
  - my recorder adds ms per call: with the recorder on, 1 of 8 sa runs went red; without it, TF saw 4/4 sa red on main.
- This explains the near-deterministic cell and the identical numbers on both trees.

**billpe.com:** the same code runs there.
- `sweep_loop` runs on the leader replica, every 60 s, once per company.
- Live Mongo is Emergent-managed Atlas (a replica set; overview F-58). Mode does not matter for this bug.
- It **can happen on live whenever there are ≥ 2 companies**, which the product supports (F-23 / F-98 sign-up). A write by company A on the leader replica that is still inside its 2 s debounce when the sweep reaches company B (or the reverse: the KKT-context flush taking another company's marks, including marks loaded from the other replica by `load_shared`) loses its read-model update.
- With exactly one company on live, the loop has one turn and the theft cannot happen.
- I could **not** check live's company count (no live access).

## 4. Classification (REQ-1254): exactly one: **A**

| Option | Verdict | Evidence |
|---|---|---|
| H (harness timing, every surface fresh within 5 s) | **rejected** | The setup's own booking stayed invisible for 5.7 s and more on 3 surfaces, and would have stayed so with no act (repro: still stale after the debounced task ran; nothing pending). Not a wait-longer problem. |
| B (a background job wrote a booking) | **rejected** | All 26 bookings in the red run are matrix setup bookings with remarks "connection matrix" by the test admin. The job involved writes no booking; it drops a read-model update. |
| **A (app freshness: the read model can miss it)** | **chosen** | §1 repro (stale 2/2 in a foreign context, fresh 1/1 in KKT); t7 trace of the theft; sweep times = the red cells; t1 timeline. |

REQ-1255: STOP. No app code changed.

## 5. Run tally (CM)
- Matrix alone on main, sa, with the recorder: **t1 red; t2, t3, t4, t7, t8, t9, t10 green** (1 of 8).
- t5 and t6 were infrastructure failures, not matrix results: the private mongod reset its connection at 78 s (t5), then refused connections (t6). There was no cgroup OOM.
- Freshness probe: f_sa 20/20 and f_rs 20/20 visible on the first read.
- Repro: 3 trials, as expected.
- Lab: private overlay mongod only (ports 27062/27063/27064), each data dir removed after its run. 1 worker, :8091, :8095 untouched. No test data on preview.

## 6. Proposed smallest fix (NOT applied; class A, so this is for the orchestrator to decide)
One file: **`backend/services/read_models.py`** (+ a regression test, e.g. `backend/tests/test_read_model_company_flush.py`, built from `evidence/repro.py`). It is not in forkpack/stack_files.txt.
1. In `_flush()`, take only the scopes that belong to the current company context; put the others back into `_dirty`, untouched. Ownership is one platform-scoped lookup of `company_id` for the marked block/project/customer ids. Then the sweep's turn for company B never takes company A's marks, and A's own turn (or A's debounced task, which runs in A's request context) refreshes them.
2. In `_flush()`, `_state.clear(...)` only the scopes whose `refresh_*` actually returned a document. A scope that refreshes to None (invisible) keeps its mark: readers keep serving from source and the next flush retries.

Why it cannot weaken a check:
- It only changes which flush refreshes a scope, and stops deleting marks that were not refreshed.
- No figure formula, cache rule, read path or test expectation changes.
- With one company it behaves exactly as today.
- The matrix test, its tool and its 5 s freshness rule stay as they are. Q-282 (10/10 alone, 5 rs + 5 sa) would then be the acceptance meter.

The harness should NOT be changed to hide this. A positive wait in `_settled` ("baseline waits until the setup's booking is visible") would turn this real Home staleness into a timeout instead of a red cell. It could be added later, but only together with the app fix.
