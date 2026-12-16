# Phase BW1: book renders off the API's loop (report)

Branch `bw1` from main 8d1f68b (0186083 + this report). Ships in R12. Trigger: OA-BK's Q-1450 speed lab, where the
website's own book builds blew website p95 up by +13,872 % (an existing capacity defect, orchestrator ruling).

## What changed
- **Profile first** (`profile.md`): the render is the CPU, not the data. Universal PDF render 59.1 s wall / 57.6 s CPU
  and History PDF 12.4 s / 12.3 s ran in `asyncio.to_thread` (same process, holding the GIL); data stages are mostly
  Mongo I/O with ≤ ~0.5 s loop CPU, so they stay on the loop. Powerful renders were already in the A1-e export worker.
- **One shared 1-process pool** (`reports_powerful/export_pool.py`, the A1-e pool, started lazily): Universal
  PDF/XLSX and History PDF/XLSX now render there too (`run_ctx`: the request's business time zone, as-of and money
  scale go with the call; Universal progress comes back through a queue; the PDF's page count returns with the file).
  The worker gets plain picklable data (≤ 6 MB) and opens no DB connection.
- **Crash / stuck:** a worker that dies, or a render past `EXPORT_RENDER_TIMEOUT_S` (default 600 s), raises
  `RenderFailed` into the caller's existing stop path ("stopped" book / history export; the Powerful request's error);
  the pool is rebuilt on the next call.
- **Busy worker (orchestrator option 3):** a quick (synchronous) Powerful export first claims the idle worker within a
  2 s grace (`export_pool.reserve`: check-and-claim on the loop with no await in between, held across the cache lookup
  and released unused on a cache hit). If it can't, the export becomes a book job on the existing CUS-1 contract —
  `202` + job (`status`, `progress`, `message: "Preparing your file…"`, `format`, `code`, `filename`) → `GET
  /powerful/books/{id}` → `/file` — built from the same cache key and render. Idle, the export is today's `200` + file.
  A CUS-1 PDF that fits the sync size converts the same way (to its existing book job). Book status/file now check the
  job's own report rights (`_allow(user, job.code)`; CUS-1 books as before).
- **History rows:** `report.powerful.export` is written by `export_section` once per export: after the file (idle) or
  at the conversion (busy), with the same entity, format and IP. A big CUS-1 book (> 150, or `background`) still writes
  none, as today. Proof: the forced-busy test counts exactly 2 rows for one converted + one idle export, and the A/B
  below compares every History row.
- **Website frontend: no change needed.** Every Powerful export button is one component
  (`frontend/src/components/powerful/Exports.jsx:23-32,46`): a `202` with an `id` already polls `/powerful/books/{id}` and
  downloads the file, for every section. Browser proof below.
- **OA-BK app path:** a 202 is already the app contract (orchestrator).

## Evidence
| Check | Result |
|---|---|
| `test_bw1_render_pool.py` (clock/scale to the worker, progress, dead worker → RenderFailed + restart, timeout, loop free, no `to_thread` render left) | 6 passed |
| `test_bw1_busy_export.py` (forced busy → 202 job → same cells, same Content-Disposition/type as the idle 200, 2 History rows; check-and-claim race) | 2 passed |
| Targeted existing suites (Powerful a1a–a2, CUS-1, J exports, MC4, UB5, history/b2, A1 shutdown, phase 4 / r1 / sec-audit) | 99 + 52 passed |
| Browser (local bw1 build, /api → bw1 lab; worker busy with a Universal PDF; SAL-1 Excel button) | `202` → "Preparing your file… 5%" (`browser_202_preparing.png`) → polled → downloaded `SAL-1-Booking-Register-2026-12-13.xlsx` (149,687 B) 53 s after the click |
| `oabk_web_ab` main vs bw1, ONE fresh volume copy, pool free, 3 people × 30 Powerful + HISTORY + Universal × PDF/XLSX | **128 exports, 0 content / 0 name / 0 status / 0 History-row differences — PASS** (`/root/bw1/web_ab5.json`) |
| Speed, r1 lab (Q-252 set-up, 1 worker, fresh volume copy, 2 trials; app-books arm not in this tree) | see below |
| Full suite, standard sa 4 shards × 1 worker (`/root/ka/tools/full_template.sh`) | **1,746 passed / 0 failed** (413 + 436 + 342 + 555) |

"Content" = PDF text + page count, XLSX cells (a PDF carries its creation time, so raw bytes always differ). The A/B
tool was corrected on the way (tools only): on one shared copy B got A's cached Universal book (now cleared before each
Universal export), and the 15-minute access token expired mid-run (now re-login every 5 min).

### Speed (website p95, all 7 Q-252 screens)
| Arm | Before (r1, main) | BW1 first cut | **BW1 (option 3), trials 1 / 2 → pooled** |
|---|---|---|---|
| base | 47.9 ms | 51.0 ms | 48.0 / 47.9 → 47.9 ms |
| website-books (20 users) | +13,872 % | +20.6 %, **17 × 504** | 54.9 / 55.3 ms (+14.4 / +15.9 %) → **+15.0 %** (55.1 ms), **0 × 504** (31 × 202, 14 × 200, 1 × 429) |
| control (S1-input) | +9,920 % | +4,277 % | +4,674 % (report compute on the loop: backlog) |
| q252 | +12.7 % | +10.0 % | +12.5 / +15.3 → +14.0 % |

Website-books ≤ +25 % (orchestrator bar for this pocket; R12 judges the final). Throughput note: with one worker and
59 s Universal PDFs in the mix, only 6 of 46 started website books finished inside the 2 × 60 s arms (39 cut by arm end).

### Memory (production is one container)
Export worker RSS: **~200 MB idle** once spawned, **~580 MB peak** after a Universal PDF (VmHWM 596 MB, settles
~485–508 MB). On main that render's memory sat in the API process instead (API VmHWM 949 MB main vs 511 MB bw1 in the
same A/B), so the total moves out of the API rather than growing.

## Backlog logged (FORK_GUIDE)
- **UB-PERF: Universal PDF render 59 s CPU** (S1) — not optimized here.
- **S1-input: Powerful report compute on the loop** (the control arm).

## Full-suite notes (honest record)
- First run had wrapper exports missing (the wrapper was lost to the DSK tar; recovered as `/root/ka/tools/full_template.sh`).
- Shard 1 then failed only `test_fuzz_walker` (500 from `/ops/offsite-copy`): DSK had deleted the backup archive the
  app's `settings.last_backup` still names — restored from off-box (sha256 verified), rule + hard refusal added (DSK note).
- Shards 2/3 errors were worktree set-up (sparse `memory/` paths, no `backend/.env` link), fixed in the worktree, not code.
- Final: shards 1–3 re-run green with shard 4 from the first run (555 passed) → 1,746 / 0.
