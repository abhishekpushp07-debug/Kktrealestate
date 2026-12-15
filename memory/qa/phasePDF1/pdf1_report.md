# PDF1 — website PDFs render off the API loop (phase-bw1r → pdf1)

The five `services/pdf_builders.py` builders (receipt, demand, statement, cost sheet, allotment) and the three docgen
builders in `services/documents.py` (reminder, schedule, cancellation, which also rendered on the loop) plus the register
merge are split into a **data step on the loop** (the same reads in the same order) and a **pure render in the BW1
pool** (`export_pool.run_ctx`, business tz / as-of / scale / wording carried). No new pool and no new worker. Routes,
rights, error codes, headers, filenames, content and audit are unchanged.

Lab: the BKA3a copy (private mongod 27141), before = phase-bw1r (:8067), after = pdf1 (:8068) on the same copy, rebuilt
from scratch for every run.

## Results
| Check | Result |
|---|---|
| **Q-1550** byte equality (`pdf1_lab.py same`; run on the final render code — later commits touch only pool failure handling and tests) | 577 jobs × 4 people = **2,308 pairs, 0 differences**, every 200 byte-equal (no generated-at mask needed). Corpus: 84 bookings × 5 PDFs, the register (first 100 + **every voided** + 20 merged multi-bill + up to 20 of **every type**: receipt, demand, statement, cost sheet, allotment, reminder, schedule, cancellation). |
| **Q-1551** (meter of 2026-12-15: PDF arm − browse-only arm, interleaved in one session, 3 trials per side) | before: **+24.1 / +7.5 / +28.6** points; after: **−1.8 / −11.4 / +1.0** points → Must ≤ 5 ✓, Plan ≤ 3 ✓ |
| Q-1551 browse-only, after − before | before +24.1 / +34.7 / +18.5 % (spread 16.2); after +17.8 / +35.2 / +31.1 % (spread 17.4); median gap +7.0, mean gap +2.3 → **within the spread** |
| Idle pool cost (`cpu_sample.sh`, every 10 s) | while the other side was measured (≈ 410 s windows) the after **worker used 0 CPU ticks** (461→461, 872→872); idle server CPU before 408 / 435 / 447 ticks, after 266 / 441 / 383 → no idle cost (the worker blocks on its queue; no poll loop) |
| PDF arm spread, for the record | before +48.2 / +42.2 / +47.1 %; after +16.0 / +23.8 / +32.1 % |
| **Q-1552** statement, 100 ledger lines, 20 tries | median 122.2 ms before, 122.0 ms after (Must ≤ 3000 ms) |
| **Worker killed mid-PDF** (`pdf1_lab.py crash`, SIGKILL while the worker is running) | 500 `INTERNAL_ERROR`, the website's answer for any failed PDF before; the next PDF 200 and byte-equal (3 tries) |
| Full suite (4 shards) | **1,929 passed, 0 failed** (467 / 462 / 487 / 513; 14 skipped); `test_live1_pool_kill.py` (new, after the split) passed with shard 2's list |

The first Q-1551 meter (absolute ≤ 15 %, website-only control) read before +29.8 / +35.0 / +36.6 %, after +18.6 / +19.9 /
+19.1 %, with browse-only alone at +14.0 / +16.5 %; ruled a meter correction (evidence: `q1551_*`, `nodocs_*`).

## Found and fixed on the way
1. **VOID watermark fonts** (`services/pdf.watermark`). Old: the watermark used whatever fonts the process had —
   plain Helvetica (Type 1) on a fresh process, the DejaVu "Helvetica" mapping after any PDF build in that process.
   Live users mostly saw **DejaVu** (any server that had built one PDF since start). With builds in the pool the API
   process would never load them, so the bytes changed. New: the watermark loads the PDF fonts itself — **always
   DejaVu**, the same on every process. Test: `test_pdf1_pool.py` (fails on the old code).
2. **Idle-killed pool worker wedged the queue (BW1 pool bug).** A worker killed while idle took the task queue's lock;
   every later render (website PDFs, Powerful, Universal) hung until the 600 s timeout, and `terminate()` could block
   the API loop on the same lock. Fix: rebuild a damaged pool before the next submit; kill + terminate off the loop.
   Tests: `test_pdf1_pool.py::test_a_worker_killed_while_idle_does_not_wedge_the_pool`, `test_live1_pool_kill.py`.
   **Live today (main 314ddcb) has the in-process old pool with no crash or timeout handling at all — LIVE1**: a probe
   against live's `export_pool.py` hung > 20 s (never answered) for a worker killed idle and one killed mid-render;
   live CUS-1 statement books would wait forever. Fixed by the chain's pool; top of the R12a release notes.
3. **FLK1:** `tests/test_bw1_busy_export.py::test_a_busy_worker_turns_the_quick_export_into_the_same_file_as_a_job`
   got 500 "Event loop is closed" when the shard split put it on an xdist worker after `test_phase3i_txn_runner.py`
   (the shared motor client bound to that test's closed loop). Test-only fix with the codebase's own pattern
   (`dbm.client._io_loop = None` in the fixture); not skipped.

RO1 (PRJ-1 row order, from BW1R) stays open — see the BW1R addendum; guard test passes on both trees.

Evidence: `evidence/` (same, speed, crash, q1551_*, nodocs_*, pvb_*, cpu.log), tools: `tools/`.
