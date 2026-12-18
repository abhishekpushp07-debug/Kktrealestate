# BW1R — BW1 replayed onto the chain (phase-ob2r1 → bw1r)

Branch `bw1r` from phase-ob2r1; `phase-bw1` (d6e3a8a, cut from main 8d1f68b) replayed with no conflicts and nothing
new (17a7e00 code, b13aee7 report). **OA-BK (phase-oabk) stays outside the chain until R12 integration.**

Lab rebuilt from scratch after the pod restart (`/var/lib/kkt_lab` wiped): a private mongod 27131 holding a fresh copy
of the preview DB; A = phase-ob2r1 (:8072), B = bw1r (:8073), the same copy. Cut runs are not counted (run 1 of the
suite lost shard 4 to a killed process group; shard 4 was re-run whole, detached).

## Results
| Check | Result |
|---|---|
| BW1's own tests (`test_bw1_render_pool.py`, `test_bw1_busy_export.py`) | 8 passed (in the suite below) |
| 128-export comparison (content, filename, status, History) | 128 exports, 8 refused on both, status 0, name 0, History 0; **content 1 — see below** |
| Powerful busy → 202 (`busy_lab.py`: worker held by a Universal PDF, 3 × 20 parallel Powerful exports) | 60 calls: **52 × 202, 8 × 200, 0 × 504, 0 × 500**; all 52 jobs finished and their files downloaded |
| Full suite (4 shards) | **1,925 passed, 0 failed** (541 / 400 / 618 / 366; 14 skipped) |

## The one content difference (both runs): PRJ-1 Excel, "Data" sheet, row ORDER only
- Same rows in both trees (`equal_ignoring_row_order: true`); repeating A gives A's order again.
- Cause, measured (`prj_order*.py`): on phase-ob2r1 a PRJ-1 **PDF** export, rendered in the API process, reorders the
  cached report rows in place, so a later PRJ-1 Excel from the same process lists the rows in a different order.
  On fresh servers with no PDF first, A and B give the **same** order (B,A,B,A all `9570c628, d045c80e, …`); after a
  PDF export, A changes (`843f2bed, …`) and B does not.
- After BW1 the PDF renders in the worker on a copy, so the Excel always has the screen's order — the order the website
  also gave before BW1 whenever no PDF had been exported first. Not a BW1 change of content; reported for the
  orchestrator's ruling.

Evidence: `web_ab_run1.json`, `web_ab_run2.json` (with the diagnosis), `busy.json`, `prj_order_fresh.log`, `tools/`.

## Ruling (orchestrator, 2026-12-15) — added on the pdf1 branch; the phase-bw1r tag is unchanged
BW1R accepted. The PRJ-1 row-order difference is **RO1, open**: observed on one copy (A only, after a PDF; same rows,
order only); mechanism not established; not reproduced on a fresh copy (4 sequences, A = B every time). The cause given
above ("the PDF renders in the API process") is withdrawn: phase-ob2r1 already renders quick exports in the old pool
worker. Guard test `tests/test_ro1_cached_rows_order.py` passes on BOTH phase-ob2r1 and the chain. One bounded
reproduction attempt (≤ 1 lab hour) in BKA5b; otherwise RO1 stays in the backlog with this evidence.
